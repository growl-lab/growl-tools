"""Compare a dataset's HDF5 file(s) with the GROWL standard columns (Task 5 of the GROWL Task Force).

For one or more data files (e.g. one per submodel) this lists every group and column, with simple
statistics, and compares them with the standard list in :mod:`growl_tools.standard_columns`:
which standard columns are present (under the standard name or a known other name), which file
columns are probably a standard column under a new name (suggestions to confirm), which standard
columns are missing, and which file columns are not in the standard list yet.

It writes two files:

    data_headers.csv     every group and column of every file, with statistics and the standard
                         column it maps to (used to keep track of which files have which columns)
    column_mapping.md    a checklist for the student: confirm the suggested matches, describe the
                         extra columns, and answer a few questions about the file

Command line::

    growl-check-columns <file>.h5 [<file2>.h5 ...] --dataset <dataset-name> [--out <folder>]
"""
import argparse
import csv
import datetime
import difflib
import os
import re
from collections import defaultdict

import h5py
import numpy as np

from . import __version__
from .standard_columns import STANDARD_COLUMNS, STANDARD_GROUPS, STANDARD_COLUMNS_VERSION
from .standard_format import convert_units, find_group

CHUNK = 2_000_000          # rows read at a time when computing statistics
MAX_LISTED_VALUES = 20     # integer/bool columns with at most this many distinct values get counts
SUGGESTION_THRESHOLD = 0.6

HEADER_FIELDS = ["file", "group", "column", "dtype", "shape", "min", "max", "example", "values",
                 "standard_group", "standard_column", "match"]
"""Columns of data_headers.csv. ``match`` is one of: standard (the file uses the standard name),
alias (a known other name), suggested (probably this standard column, to be confirmed), extra
(not in the standard list), or empty for groups that are not in the standard list."""


# ---------------------------------------------------------------------------------------------
# reading the file
# ---------------------------------------------------------------------------------------------

def _fmt(x):
    if isinstance(x, (bytes, np.bytes_)):
        return x.decode(errors="replace").strip()
    if isinstance(x, (float, np.floating)):
        return f"{x:.6g}"
    return str(x)


def _column_stats(d, quick=False):
    """min, max, example and (for columns with few distinct values) value counts."""
    out = {"min": "", "max": "", "example": "", "values": ""}
    if d.ndim == 0 or d.shape[0] == 0:
        return out
    out["example"] = _fmt(d[0] if d.ndim == 1 else d[0, 0])
    if quick or d.ndim != 1:
        return out
    kind = d.dtype.kind
    if kind in "iufb":
        lo, hi = np.inf, -np.inf
        counts = defaultdict(int) if kind in "iub" else None
        for i in range(0, d.shape[0], CHUNK):
            block = d[i:i + CHUNK]
            if kind == "f":
                block = block[np.isfinite(block)]
                if block.size == 0:
                    continue
            lo, hi = min(lo, block.min()), max(hi, block.max())
            if counts is not None:
                vals, n = np.unique(block, return_counts=True)
                for v, k in zip(vals, n):
                    counts[v] += int(k)
                if len(counts) > MAX_LISTED_VALUES:
                    counts = None
        if np.isfinite(lo):
            out["min"], out["max"] = _fmt(lo), _fmt(hi)
        if counts:
            out["values"] = "; ".join(f"{_fmt(v)}: {k}" for v, k in sorted(counts.items()))
    return out


def scan_file(path, quick=False):
    """Return {"groups": {group: {"n_rows", "attrs", "columns": {name: info}}}, "attrs": {...}}."""
    result = {"path": path, "size_gb": os.path.getsize(path) / 1e9, "groups": {}, "attrs": {}}
    with h5py.File(path, "r") as f:
        result["attrs"] = {k: _fmt(v) for k, v in f.attrs.items()}
        for gname, g in f.items():
            if not isinstance(g, h5py.Group):
                continue
            cols = {}
            for cname, d in g.items():
                if not isinstance(d, h5py.Dataset):
                    continue
                info = {"dtype": str(d.dtype), "shape": "x".join(map(str, d.shape))}
                info.update(_column_stats(d, quick))
                cols[cname] = info
            n_rows = max((g[c].shape[0] for c in cols if g[c].ndim >= 1), default=0)
            result["groups"][gname] = {"n_rows": n_rows, "columns": cols,
                                       "attrs": {k: _fmt(v) for k, v in g.attrs.items()}}
    return result


# ---------------------------------------------------------------------------------------------
# comparing with the standard list
# ---------------------------------------------------------------------------------------------

def _norm(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _suggest(column, std_group):
    """Best standard column in ``std_group`` for an unknown file column, or (None, 0)."""
    best, score = None, 0.0
    for std_name, info in STANDARD_COLUMNS[std_group].items():
        for candidate in [std_name] + [a["name"] for a in info["aliases"]]:
            r = difflib.SequenceMatcher(None, _norm(column), _norm(candidate)).ratio()
            if r > score:
                best, score = std_name, r
    return (best, score) if score >= SUGGESTION_THRESHOLD else (None, score)


def _range_note(std_group, std_col, unit_in_file, stats):
    """Sanity check of a column's min/max against the expected range of the standard column."""
    rng = STANDARD_COLUMNS[std_group][std_col]["expected_range"]
    if rng is None or stats["min"] == "":
        return ""
    try:
        lo, hi = (float(convert_units(float(stats[k]), unit_in_file,
                                      STANDARD_COLUMNS[std_group][std_col]["unit"]))
                  for k in ("min", "max"))
    except ValueError:
        return f"unit {unit_in_file!r} cannot be converted; check by hand"
    exp_lo, exp_hi = rng
    if (exp_lo is not None and lo < exp_lo) or (exp_hi is not None and hi > exp_hi):
        return f"outside the expected range {exp_lo}–{exp_hi}: check the unit and definition"
    return "ok"


def compare(scan):
    """Map every group and column of a scanned file onto the standard list."""
    file_groups = list(scan["groups"])
    group_map, used = {}, set()
    for std_group in STANDARD_COLUMNS:
        g, how = find_group(file_groups, std_group)
        group_map[std_group] = (g, how)
        if g is not None:
            used.add(g)

    columns, missing = [], []
    for std_group, (g, _) in group_map.items():
        if g is None:
            missing += [(std_group, c, "whole group missing") for c in STANDARD_COLUMNS[std_group]]
            continue
        file_cols = scan["groups"][g]["columns"]
        matched = {}
        for std_col, info in STANDARD_COLUMNS[std_group].items():
            if std_col in file_cols:
                matched[std_col] = (std_col, info["unit"], "standard")
                continue
            for a in info["aliases"]:
                if a["name"] in file_cols:
                    matched[std_col] = (a["name"], a["unit"], "alias")
                    break
        by_file = {v[0]: k for k, v in matched.items()}
        for col, stats in file_cols.items():
            if col in by_file:
                std_col = by_file[col]
                name, unit, how = matched[std_col]
                columns.append(dict(group=g, column=col, std_group=std_group, std_col=std_col,
                                    match=how, unit=unit, stats=stats,
                                    check=_range_note(std_group, std_col, unit, stats)))
            else:
                sugg, score = _suggest(col, std_group)
                if sugg is not None and sugg in matched:
                    sugg = None        # that standard column is already present under another name
                columns.append(dict(group=g, column=col, std_group=std_group, std_col=sugg or "",
                                    match="suggested" if sugg else "extra", unit="",
                                    stats=stats, score=score,
                                    check=_range_note(std_group, sugg, STANDARD_COLUMNS[std_group][sugg]["unit"], stats) if sugg else ""))
        for std_col in STANDARD_COLUMNS[std_group]:
            if std_col not in matched:
                missing.append((std_group, std_col, ""))
    for g in file_groups:
        if g not in used:
            for col, stats in scan["groups"][g]["columns"].items():
                columns.append(dict(group=g, column=col, std_group="", std_col="", match="",
                                    unit="", stats=stats, check=""))
    return {"groups": group_map, "columns": columns, "missing": missing}


# ---------------------------------------------------------------------------------------------
# writing the outputs
# ---------------------------------------------------------------------------------------------

def write_data_headers(scans, comparisons, out_path):
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=HEADER_FIELDS, lineterminator="\n")
        w.writeheader()
        for scan, comp in zip(scans, comparisons):
            fname = os.path.basename(scan["path"])
            for c in comp["columns"]:
                info = scan["groups"][c["group"]]["columns"][c["column"]]
                w.writerow({"file": fname, "group": c["group"], "column": c["column"],
                            "dtype": info["dtype"], "shape": info["shape"], "min": info["min"],
                            "max": info["max"], "example": info["example"],
                            "values": info["values"], "standard_group": c["std_group"],
                            "standard_column": c["std_col"], "match": c["match"]})


def _md_cell(x):
    return str(x).replace("|", "\\|").replace("\n", " ")


def column_mapping_markdown(dataset, scans, comparisons):
    scan, comp = scans[0], comparisons[0]
    cols = comp["columns"]
    found = [c for c in cols if c["match"] in ("standard", "alias")]
    sugg = [c for c in cols if c["match"] == "suggested"]
    extra = [c for c in cols if c["match"] in ("extra", "")]
    n_std = sum(len(v) for v in STANDARD_COLUMNS.values())
    tier1 = [(g, c) for g, cs in STANDARD_COLUMNS.items() for c, i in cs.items() if i["tier"] == 1]
    found_set = {(c["std_group"], c["std_col"]) for c in found}
    warnings = [c for c in found + sugg if c["check"] not in ("", "ok")]

    out = [f"# {dataset}: column mapping", "",
           f"Generated by `growl-check-columns` (growl-tools {__version__}, standard columns "
           f"{STANDARD_COLUMNS_VERSION}) on {datetime.date.today().isoformat()}. The standard "
           "columns are described in the growl-tools documentation (`docs/standard_columns.md`).",
           "",
           "Please go through the sections marked **(to do)** and open a pull request with this "
           "file and `data_headers.csv`.", "",
           "Files checked:", ""]
    for s in scans:
        out.append(f"- `{os.path.basename(s['path'])}` ({s['size_gb']:.2f} GB)")
    out += ["", "## Summary", "", "| | |", "|---|---|",
            f"| Standard columns found | {len(found_set)} of {n_std} "
            f"(tier 1: {sum(1 for t in tier1 if t in found_set)} of {len(tier1)}) |",
            f"| Possible matches to confirm | {len(sugg)} |",
            f"| Standard columns missing | {len(comp['missing'])} |",
            f"| Columns not in the standard list | {len(extra)} |",
            f"| Sanity-check warnings | {len(warnings)} |", ""]

    out += ["## Groups", "", "| Group in the file | Rows | Standard group | One row = |",
            "|---|---|---|---|"]
    rev = {g: sg for sg, (g, _) in comp["groups"].items() if g}
    for g, info in scan["groups"].items():
        sg = rev.get(g, "")
        row = STANDARD_GROUPS[sg]["row"] if sg else "(not in the standard list: please describe below)"
        out.append(f"| `{g}` | {info['n_rows']:,} | {('`'+sg+'`') if sg else '-'} | {row} |")
    out.append("")

    out += ["## Possible matches (to do)", "",
            "These columns are probably a standard column under a new name. Tick the box if the "
            "column is the same quantity, with the same definition, and write its unit. If it is "
            "not, leave the box empty and describe the column under \"Columns not in the "
            "standard list\".", ""]
    if not sugg:
        out += ["None.", ""]
    for c in sugg:
        st = c["stats"]; info = STANDARD_COLUMNS[c["std_group"]][c["std_col"]]
        rng = f"values {st['min']} to {st['max']}" if st["min"] != "" else f"example {st['example']}"
        out.append(f"- [ ] `{c['group']}/{c['column']}` ({rng}) is `{c['std_group']}/{c['std_col']}` "
                   f"({info['description'].split('.')[0]}; standard unit: {info['unit'] or 'none'}). "
                   f"Unit in the file: ")
    out.append("")

    out += ["## Found under the standard name or a known other name", "",
            "| Standard column | Name in the file | Unit | Min | Max | Check |",
            "|---|---|---|---|---|---|"]
    for c in found:
        st = c["stats"]
        out.append(f"| `{c['std_group']}/{c['std_col']}` | `{c['group']}/{c['column']}` | "
                   f"{c['unit'] or '-'} | {st['min']} | {st['max']} | {_md_cell(c['check'])} |")
    out.append("")

    out += ["## Standard columns missing from this file", ""]
    by_group = defaultdict(list)
    for g, c, why in comp["missing"]:
        by_group[(g, why)].append(c)
    if not by_group:
        out.append("None.")
    for (g, why), cs in by_group.items():
        note = f" ({why})" if why else ""
        out.append(f"- `{g}`{note}: " + ", ".join(f"`{c}`" for c in cs))
    if any(g == "systems" and why for (g, why) in by_group):
        out.append("\nWithout the group of all simulated binaries, the total number of simulated "
                   "binaries (needed for the formation efficiency) has to come from the paper.")
    out.append("")

    out += ["## Columns not in the standard list (to do)", "",
            "Please fill in the unit, what the column is, and where you found this (paper "
            "section, code documentation).", "",
            "| Group | Column | dtype | Min | Max | Example | Unit | What it is | Source |",
            "|---|---|---|---|---|---|---|---|---|"]
    for c in extra:
        info = scan["groups"][c["group"]]["columns"][c["column"]]
        out.append(f"| `{c['group']}` | `{c['column']}` | {info['dtype']} | {info['min']} | "
                   f"{info['max']} | {_md_cell(info['example'])} | | | |")
    out.append("")

    if len(scans) > 1:
        out += ["## Differences between the files", ""]
        sets = [{(g, c) for g, i in s["groups"].items() for c in i["columns"]} for s in scans]
        common = set.intersection(*sets)
        diffs = False
        for s, cols_s in zip(scans, sets):
            only = sorted(cols_s - common)
            if only:
                diffs = True
                out.append(f"- only in some files, present in `{os.path.basename(s['path'])}`: "
                           + ", ".join(f"`{g}/{c}`" for g, c in only))
        out += (["All files have the same groups and columns."] if not diffs else []) + [""]

    out += ["## Sanity checks", ""]
    out += [f"- `{c['group']}/{c['column']}`: {c['check']}" for c in warnings] or ["No warnings."]
    out.append("")

    weight = next((c for c in found if c["std_col"] == "weight"), None)
    attrs = {**scan["attrs"], **{f"{g}: {k}": v for g, i in scan["groups"].items()
                                 for k, v in i["attrs"].items()}}
    out += ["## About this file (to do)", "",
            "Please answer these questions; some answers are filled in where the script could "
            "find them.", "",
            "1. **What is one row in each group?** See the table of groups; describe any group "
            "that is not in the standard list:",
            "2. **How many binaries were simulated in total, and where does this number come "
            "from?** " + (f"`{comp['groups']['systems'][0]}` has "
                          f"{scan['groups'][comp['groups']['systems'][0]]['n_rows']:,} rows."
                          if comp["groups"]["systems"][0] else
                          "The file has no group of all simulated binaries; take the number from "
                          "the paper:"),
            "3. **Are the systems weighted?** " + (
                f"Yes: weight column `{weight['column']}` (min {weight['stats']['min']}, max "
                f"{weight['stats']['max']}). Sum the weights instead of counting rows."
                if weight else "No weight column was found. Check in the paper how the binaries "
                               "were sampled:"),
            "4. **Units that are not stated in the file, and where you found them:**",
            "5. **HDF5 attributes found:** " + ("; ".join(f"{k} = {v}" for k, v in attrs.items())
                                                if attrs else "none."),
            ""]
    return "\n".join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description="Compare HDF5 data files with the GROWL standard "
                                            "columns and write data_headers.csv and "
                                            "column_mapping.md.")
    p.add_argument("files", nargs="+", help="HDF5 data file(s), e.g. one per submodel")
    p.add_argument("--dataset", required=True, help="dataset name, e.g. vanson-2022-nopeaks")
    p.add_argument("--out", default=".", help="folder to write the two files to")
    p.add_argument("--quick", action="store_true",
                   help="skip min/max and value counts (faster for very large files)")
    a = p.parse_args(argv)
    os.makedirs(a.out, exist_ok=True)
    scans = [scan_file(f, quick=a.quick) for f in a.files]
    comps = [compare(s) for s in scans]
    write_data_headers(scans, comps, os.path.join(a.out, "data_headers.csv"))
    with open(os.path.join(a.out, "column_mapping.md"), "w") as fh:
        fh.write(column_mapping_markdown(a.dataset, scans, comps))
    c = comps[0]["columns"]
    print(f"{len([x for x in c if x['match'] in ('standard', 'alias')])} standard columns found, "
          f"{len([x for x in c if x['match'] == 'suggested'])} possible matches, "
          f"{len(comps[0]['missing'])} missing, "
          f"{len([x for x in c if x['match'] in ('extra', '')])} not in the standard list.")
    print(f"Wrote {os.path.join(a.out, 'data_headers.csv')} and "
          f"{os.path.join(a.out, 'column_mapping.md')}")


if __name__ == "__main__":
    main()
