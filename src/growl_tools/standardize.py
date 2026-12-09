"""Convert a dataset's HDF5 file(s) to the GROWL standard format (Task 6 of the GROWL Task Force).

For every input file (one per submodel) this writes ``growl_standard.h5`` next to it:

    systems/, double_compact_objects/, mass_transfer/, common_envelopes/, supernovae/, rates/
                    the standard groups that the file has, with every known column under its
                    standard name and in its standard unit (attributes: unit, description,
                    original_group, original_name, original_unit)
    extra/<group>/  columns that are not in the standard list (yet), copied unchanged
    run_details/    the run settings (COMPAS Run_Details), copied unchanged

Columns that the file does not store are added where possible: delay_time, the common-envelope
summary of each double compact object, mt_episode_number, and metallicity_zams and weight copied
from systems (see growl_tools.derive). The root attributes record where the file came from.

After writing, the row counts are checked and a sample of values is compared with the original.
A Markdown report (standardization_report.md) summarises what was done, for the repository.

Command line::

    growl-standardize <PATH>/<dataset>/*/<file>.h5 --dataset <dataset-name> \\
        [--mapping column_mapping.md] [--report <folder>] [--skip-groups mass_transfer ...]
"""

import argparse
import datetime
import os
import re

import h5py
import numpy as np

from . import __version__
from .check_columns import SETTINGS_GROUPS, compare, file_labels, scan_file
from .derive import ce_summary, delay_time, mt_episode_numbers
from .standard_columns import STANDARD_COLUMNS, STANDARD_COLUMNS_VERSION
from .standard_format import convert_units, unit_from_attribute

STANDARD_FILE_VERSION = "0.1-draft"
OUTPUT_NAME = "growl_standard.h5"
CHUNK = 2_000_000
N_SPOT_CHECKS = 1000


# ---------------------------------------------------------------------------------------------
# the plan: which file column goes where
# ---------------------------------------------------------------------------------------------


def parse_confirmed_matches(path):
    """Matches that a student confirmed in column_mapping.md (ticked boxes):
    {(file group, file column): (standard group, standard column, unit in the file)}."""
    if path is None:
        return {}
    pattern = re.compile(
        r"^- \[[xX]\] `([^`/]+)/([^`]+)`.*? is `([^`/]+)/([^`]+)`.*?"
        r"Unit in the file:\s*(.*)$"
    )
    out = {}
    for line in open(path, encoding="utf-8"):
        m = pattern.match(line.strip())
        if m:
            unit = m.group(5).strip().strip("`")
            unit = "" if unit.lower() in ("", "none", "-", "dimensionless") else unit
            out[(m.group(1), m.group(2))] = (m.group(3), m.group(4), unit_from_attribute(unit))
    return out


def make_plan(scan, comp, confirmed=None, skip_groups=()):
    """List of (file group, file column, target path, unit in file, standard unit, how)."""
    confirmed = confirmed or {}
    rev = {g: sg for sg, (g, _) in comp["groups"].items() if g}
    plan, used = [], set()
    for c in comp["columns"]:
        g, col = c["group"], c["column"]
        target_group = rev.get(g)
        if target_group in skip_groups:
            continue
        key = (g, col)
        if c["match"] in ("standard", "alias"):
            std_unit = STANDARD_COLUMNS[c["std_group"]][c["std_col"]]["unit"]
            target, how = f"{target_group}/{c['std_col']}", c["match"]
            unit = c["unit"]
        elif key in confirmed:
            sg, sc, unit = confirmed[key]
            std_unit = STANDARD_COLUMNS[sg][sc]["unit"]
            target, how = f"{target_group}/{sc}", "confirmed"
        else:
            target, how, unit, std_unit = f"extra/{g}/{col}", "extra", None, None
        if target in used:  # two file columns for one standard column
            target, how, unit, std_unit = f"extra/{g}/{col}", "extra (duplicate)", None, None
        used.add(target)
        plan.append((g, col, target, unit, std_unit, how))
    for g in scan["groups"]:
        if g in SETTINGS_GROUPS:
            for col in scan["groups"][g]["columns"]:
                plan.append((g, col, f"run_details/{col}", None, None, "settings"))
    return plan


# ---------------------------------------------------------------------------------------------
# writing
# ---------------------------------------------------------------------------------------------


def _create(out, path, shape, dtype):
    kwargs = {}
    if len(shape) >= 1 and shape[0] > 1000 and np.dtype(dtype).kind in "iufb":
        kwargs = dict(chunks=True, compression="gzip", compression_opts=1, shuffle=True)
    return out.create_dataset(path, shape=shape, dtype=dtype, **kwargs)


def _copy_column(src, out, target, unit, std_unit):
    """Copy one column in chunks, converting its unit; (N, 1) arrays become (N,)."""
    shape = src.shape
    flat = len(shape) == 2 and shape[1] == 1
    new_shape = (shape[0],) if flat else shape
    convert = unit is not None and std_unit is not None and unit != std_unit and src.dtype.kind in "iuf"
    dtype = np.float64 if convert else src.dtype
    dset = _create(out, target, new_shape, dtype)
    if len(shape) == 0:
        dset[()] = src[()]
        return dset
    for i in range(0, shape[0], CHUNK):
        block = src[i : i + CHUNK]
        if flat:
            block = block.ravel()
        if convert:
            block = convert_units(block.astype(np.float64), unit, std_unit)
        dset[i : i + len(block)] = block
    return dset


def _set_attrs(dset, group, name, original_group, original_name, unit, std_unit, how):
    info = STANDARD_COLUMNS.get(group, {}).get(name)
    dset.attrs["unit"] = (std_unit if std_unit is not None else (unit or "")) or ""
    if info:
        dset.attrs["description"] = info["description"]
    dset.attrs["original_group"] = original_group
    dset.attrs["original_name"] = original_name
    if unit is not None and std_unit is not None and unit != std_unit:
        dset.attrs["original_unit"] = unit
    dset.attrs["mapped_as"] = how


def _write_derived(out, group, name, values, how):
    dset = _create(out, f"{group}/{name}", values.shape, values.dtype)
    dset[...] = values
    info = STANDARD_COLUMNS[group][name]
    dset.attrs["unit"] = info["unit"]
    dset.attrs["description"] = info["description"]
    dset.attrs["derived_by"] = how
    return f"{group}/{name}"


def _add_derived(out, comp, notes):
    """Add the columns that the file does not store but that can be computed or copied."""
    added = []
    have = lambda g, c: f"{g}/{c}" in out
    # copies from systems into the DCO table, matching rows on seed
    for col in comp["copied"]:
        if have("double_compact_objects", col) or not have("systems", col):
            continue
        sys_seed = out["systems/seed"][()]
        order = np.argsort(sys_seed)
        dco_seed = out["double_compact_objects/seed"][()]
        idx = np.searchsorted(sys_seed[order], dco_seed)
        idx = np.clip(idx, 0, len(order) - 1)
        found = sys_seed[order][idx] == dco_seed
        if not found.all():
            notes.append(
                f"{(~found).sum()} double compact objects have no row in systems; {col} is set to NaN for them."
            )
        values = out[f"systems/{col}"][()][order][idx].astype(np.float64)
        values[~found] = np.nan
        added.append(
            _write_derived(out, "double_compact_objects", col, values, "copied from systems, matching rows on seed")
        )
    computed = {c for _, c in comp["computed"]}
    if "delay_time" in computed and not have("double_compact_objects", "delay_time"):
        d = out["double_compact_objects"]
        added.append(
            _write_derived(
                out,
                "double_compact_objects",
                "delay_time",
                delay_time(d["dco_formation_time"][()], d["coalescence_time"][()]),
                "dco_formation_time + coalescence_time",
            )
        )
    if (
        computed & {"n_common_envelopes", "optimistic_ce", "immediate_rlof_after_ce"}
        and have("common_envelopes", "seed")
        and have("double_compact_objects", "seed")
    ):
        ce = out["common_envelopes"]
        summary = ce_summary(
            out["double_compact_objects/seed"][()],
            ce["seed"][()],
            ce["optimistic_ce"][()] if "optimistic_ce" in ce else None,
            ce["immediate_rlof_after_ce"][()] if "immediate_rlof_after_ce" in ce else None,
        )
        for col, values in summary.items():
            if col in computed and not have("double_compact_objects", col):
                added.append(
                    _write_derived(
                        out, "double_compact_objects", col, values, "summary of the common_envelopes rows of the binary"
                    )
                )
    if "mt_episode_number" in computed and not have("mass_transfer", "mt_episode_number"):
        m = out["mass_transfer"]
        get = lambda c: m[c][()] if c in m else None
        values = mt_episode_numbers(
            m["seed"][()],
            m["stellar_type1_before_mt"][()],
            m["stellar_type2_before_mt"][()],
            m["rlof1_before_mt"][()],
            m["rlof2_before_mt"][()],
            m["rlof1_after_mt"][()],
            m["rlof2_after_mt"][()],
            mt_event_number=get("mt_event_number"),
            time_before_mt=get("time_before_mt"),
            time_after_mt=get("time_after_mt"),
        )
        added.append(
            _write_derived(out, "mass_transfer", "mt_episode_number", values, "growl_tools.derive.mt_episode_numbers")
        )
    return added


# ---------------------------------------------------------------------------------------------
# checks
# ---------------------------------------------------------------------------------------------


def _checks(src_path, out_path, plan):
    """Row counts per group, and a sample of converted values compared with the original."""
    problems, n_checked = [], 0
    rng = np.random.default_rng(0)
    with h5py.File(src_path, "r") as src, h5py.File(out_path, "r") as out:
        for g in out:
            # rates: dco_mask, merger_rate and redshift_bin_edges have different lengths by design
            if g in ("extra", "run_details", "rates") or not isinstance(out[g], h5py.Group):
                continue
            lengths = {k: v.shape[0] for k, v in out[g].items() if v.ndim >= 1}
            if len(set(lengths.values())) > 1:
                problems.append(f"`{g}`: columns have different lengths {sorted(set(lengths.values()))}")
        for og, oc, target, unit, std_unit, how in plan:
            if how in ("settings",):
                continue
            s, o = src[og][oc], out[target]
            if s.shape[0] != o.shape[0]:
                problems.append(f"`{target}`: {o.shape[0]} rows, original has {s.shape[0]}")
                continue
            if s.shape[0] == 0 or s.ndim == 0:
                continue
            idx = np.unique(rng.integers(0, s.shape[0], min(N_SPOT_CHECKS, s.shape[0])))
            a, b = s[idx.tolist()], o[idx.tolist()]
            if a.ndim == 2 and a.shape[1] == 1:  # legacy (N, 1) columns
                a = a.ravel()
            a = a.reshape(len(idx), -1) if a.ndim > 1 else a
            b = b.reshape(len(idx), -1) if b.ndim > 1 else b
            if a.dtype.kind in "iuf" and b.dtype.kind == "f":
                expected = (
                    convert_units(a.astype(np.float64), unit, std_unit)
                    if (unit and std_unit and unit != std_unit)
                    else a.astype(np.float64)
                )
                ok = np.allclose(b, expected, rtol=1e-12, atol=0, equal_nan=True)
            else:
                ok = np.array_equal(a.ravel(), b.ravel())
            n_checked += 1
            if not ok:
                problems.append(f"`{target}`: values differ from `{og}/{oc}`")
    return problems, n_checked


# ---------------------------------------------------------------------------------------------
# one file
# ---------------------------------------------------------------------------------------------


def standardize_file(path, dataset, submodel, out_path=None, confirmed=None, skip_groups=(), overwrite=False):
    """Write the standardized version of one data file; return a summary for the report."""
    out_path = out_path or os.path.join(os.path.dirname(os.path.abspath(path)), OUTPUT_NAME)
    if os.path.exists(out_path) and not overwrite:
        raise FileExistsError(f"{out_path} exists; use --overwrite to replace it")
    scan = scan_file(path, quick=True)
    comp = compare(scan)
    plan = make_plan(scan, comp, confirmed, skip_groups)
    notes, tmp = [], out_path + ".tmp"
    with h5py.File(path, "r") as src, h5py.File(tmp, "w") as out:
        out.attrs.update({
            "growl_standard_file_version": STANDARD_FILE_VERSION,
            "growl_standard_columns_version": STANDARD_COLUMNS_VERSION,
            "growl_tools_version": __version__,
            "dataset": dataset,
            "submodel": submodel,
            "source_file": os.path.basename(path),
            "source_size_bytes": os.path.getsize(path),
            "created": datetime.date.today().isoformat(),
        })
        for og, oc, target, unit, std_unit, how in plan:
            dset = _copy_column(src[og][oc], out, target, unit, std_unit)
            _set_attrs(dset, target.split("/")[0], target.split("/")[-1], og, oc, unit, std_unit, how)
        for g in out:
            if g in STANDARD_COLUMNS:
                orig = comp["groups"][g][0]
                out[g].attrs["original_group"] = orig or ""
        added = _add_derived(out, comp, notes)
    os.replace(tmp, out_path)
    problems, n_checked = _checks(path, out_path, plan)
    return {
        "path": path,
        "out_path": out_path,
        "submodel": submodel,
        "scan": scan,
        "comp": comp,
        "plan": plan,
        "added": added,
        "notes": notes,
        "problems": problems,
        "n_checked": n_checked,
        "skipped_groups": [g for g in skip_groups if comp["groups"].get(g, (None,))[0]],
        "size_gb": os.path.getsize(out_path) / 1e9,
    }


# ---------------------------------------------------------------------------------------------
# report
# ---------------------------------------------------------------------------------------------


def report_markdown(dataset, results, labels):
    out = [
        f"# {dataset}: standardization report",
        "",
        f"Generated by `growl-standardize` (growl-tools {__version__}, standard columns "
        f"{STANDARD_COLUMNS_VERSION}) on {datetime.date.today().isoformat()}. The standardized "
        f"files (`{OUTPUT_NAME}`) are kept with the data, not in this repository.",
        "",
    ]
    out += [
        "## Summary",
        "",
        "| Submodel | Original file | Standardized file (GB) | Columns "
        "converted | Unit conversions | Columns added | Extra columns kept | Checks |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r, label in zip(results, labels):
        plan = r["plan"]
        std = [p for p in plan if p[5] in ("standard", "alias", "confirmed")]
        conv = [p for p in std if p[3] and p[4] and p[3] != p[4]]
        extra = [p for p in plan if p[5].startswith("extra")]
        checks = "ok" if not r["problems"] else f"{len(r['problems'])} problem(s)"
        out.append(
            f"| `{r['submodel']}` | `{label}` | {r['size_gb']:.2f} | {len(std)} | "
            f"{len(conv)} | {len(r['added'])} | {len(extra)} | {checks} "
            f"({r['n_checked']} columns spot-checked) |"
        )
    out.append("")
    for r, label in zip(results, labels):
        plan = r["plan"]
        out += [f"## Submodel `{r['submodel']}`", "", f"Original file: `{label}`", ""]
        groups = [(sg, g) for sg, (g, _) in r["comp"]["groups"].items() if g]
        out += ["| Standard group | Original group | Rows |", "|---|---|---|"]
        for sg, g in groups:
            skipped = " (skipped)" if sg in r["skipped_groups"] else ""
            out.append(f"| `{sg}`{skipped} | `{g}` | {r['scan']['groups'][g]['n_rows']:,} |")
        out.append("")
        conv = [p for p in plan if p[3] and p[4] and p[3] != p[4]]
        out += ["Unit conversions:", ""]
        out += [f"- `{p[2]}`: {p[3]} → {p[4]} (from `{p[0]}/{p[1]}`)" for p in conv] or ["- none"]
        out += ["", "Columns added:", ""]
        out += [f"- `{a}`" for a in r["added"]] or ["- none"]
        confirmed = [p for p in plan if p[5] == "confirmed"]
        if confirmed:
            out += ["", "Matches confirmed in `column_mapping.md`:", ""]
            out += [f"- `{p[0]}/{p[1]}` → `{p[2]}`" for p in confirmed]
        extra = [p for p in plan if p[5].startswith("extra")]
        out += [
            "",
            f"Columns kept under `extra/` ({len(extra)}): "
            + (", ".join(f"`{p[0]}/{p[1]}`" for p in extra) if extra else "none"),
        ]
        tier1 = [f"`{g}/{c}`" for g, c, _ in r["comp"]["missing"] if STANDARD_COLUMNS[g][c]["tier"] == 1]
        out += ["", "Tier-1 columns not in the standardized file: " + (", ".join(tier1) or "none")]
        out += [
            "",
            "Checks: "
            + (
                "all row counts match, and the spot-checked values agree with the original file."
                if not r["problems"]
                else ""
            ),
        ]
        out += [f"- {p}" for p in r["problems"]]
        out += [f"- note: {n}" for n in r["notes"]]
        out.append("")
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Convert data files to the GROWL standard format (growl_standard.h5 next to each file)."
    )
    p.add_argument("files", nargs="+", help="HDF5 data file(s), one per submodel")
    p.add_argument("--dataset", required=True, help="dataset name, e.g. vanson-2022-nopeaks")
    p.add_argument("--mapping", help="column_mapping.md from Task 5 (to use the confirmed matches)")
    p.add_argument("--report", default=".", help="folder for standardization_report.md")
    p.add_argument(
        "--skip-groups", nargs="*", default=[], help="standard groups to leave out, e.g. mass_transfer (very large)"
    )
    p.add_argument("--overwrite", action="store_true", help="replace existing growl_standard.h5")
    a = p.parse_args(argv)
    confirmed = parse_confirmed_matches(a.mapping)
    labels = file_labels(a.files)
    results = []
    for f, label in zip(a.files, labels):
        submodel = os.path.basename(os.path.dirname(os.path.abspath(f)))
        print(f"Standardizing {label} (submodel {submodel}) ...", flush=True)
        r = standardize_file(
            f, a.dataset, submodel, confirmed=confirmed, skip_groups=a.skip_groups, overwrite=a.overwrite
        )
        print(
            f"  wrote {r['out_path']} ({r['size_gb']:.2f} GB); "
            + ("checks ok" if not r["problems"] else f"{len(r['problems'])} problem(s)")
        )
        results.append(r)
    os.makedirs(a.report, exist_ok=True)
    report = os.path.join(a.report, "standardization_report.md")
    with open(report, "w") as fh:
        fh.write(report_markdown(a.dataset, results, labels))
    print(f"Wrote {report}")


if __name__ == "__main__":
    main()
