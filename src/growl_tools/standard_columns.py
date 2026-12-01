"""The GROWL standard columns: code-neutral names, units, descriptions and known aliases.

DRAFT, version 0.2. This list is the reference that every dataset in the GROWL catalog is
compared against (see :mod:`growl_tools.check_columns`). The tier-1 columns are the columns of
the file every GROWL Task Force member knows from the onboarding tutorials, plus the initial
semi-major axis:

    van Son et al. (2022a, 2023) fiducial COMPAS simulation, ``COMPAS_Output_wWeights.h5``,
    Zenodo https://doi.org/10.5281/zenodo.7612755

Naming conventions
    - lowercase with underscores, independent of the simulation code;
    - ``1`` and ``2`` are the star labels: star 1 is the initially more massive star. So
      ``mass1_dco`` is the compact object that star 1 became, not necessarily the heavier one;
    - ``_zams`` marks values at birth (zero-age main sequence), ``_dco`` at the formation of the
      double compact object.

The names a code actually uses (e.g. COMPAS ``Mass@ZAMS(1)``) are listed as aliases, each with its
own unit and the datasets it was seen in. When a dataset uses a new name for a quantity that is
already here, add an alias; when it has a useful column that is not here yet, add an entry. The
documentation page ``docs/standard_columns.md`` is generated from this file
(``python -m growl_tools.standard_columns > docs/standard_columns.md``), so edit this file, not the
page.

Each column entry has these fields:

    dtype           dtype in the reference file
    unit            standard physical unit ("" for dimensionless numbers, flags, IDs and codes)
    description     what the column means
    aliases         list of {"name", "unit", "seen_in"}: names used in data files for exactly this
                    quantity, the unit they are stored in, and the datasets they were found in
    tier            1 = needed for the catalog, 2 = useful
    expected_range  (min, max) of physically sensible values in the standard unit, or None;
                    used for sanity checks only
    notes           conventions and traps
    status          "to_check" (drafted, not yet reviewed) or "checked" (reviewed by a mentor)

The units and descriptions were drafted from the COMPAS output documentation
(https://compas.readthedocs.io/en/latest/pages/User%20guide/COMPAS%20output/standard-logfiles-record-specification.html);
the reference file itself carries no unit attributes.
"""

STANDARD_COLUMNS_VERSION = "0.2-draft"

REFERENCE_DATASET = {
    "name": "van Son et al. (2022a, 2023) fiducial COMPAS model (onboarding tutorial file)",
    "file": "COMPAS_Output_wWeights.h5",
    "doi": "10.5281/zenodo.7612755",
    "papers": ["arXiv:2110.01634", "arXiv:2209.13609"],
}

VAN_SON = "vanson-2023-sfrd"   # the dataset folder of the tutorial file

# Group aliases ending in "*" are matched by prefix (the COMPAS Rates group name encodes the
# star formation history parameters used for that cosmic integration).
STANDARD_GROUPS = {
    "systems": {
        "row": "one simulated binary (every binary that was evolved, whatever its outcome)",
        "aliases": ["BSE_System_Parameters", "SystemParameters"],
        "notes": "Needed to know how many binaries were simulated, and so for the formation "
                 "efficiency. 'SystemParameters' is the older COMPAS name "
                 "(seen in vanson-2022-weightymatter).",
        "status": "to_check",
    },
    "double_compact_objects": {
        "row": "one binary that formed a double compact object (BH+BH, BH+NS or NS+NS)",
        "aliases": ["BSE_Double_Compact_Objects", "DoubleCompactObjects"],
        "notes": "'DoubleCompactObjects' is the older COMPAS name "
                 "(seen in vanson-2022-weightymatter).",
        "status": "to_check",
    },
    "mass_transfer": {
        "row": "one mass-transfer event (Roche-lobe overflow); a binary can have several rows",
        "aliases": ["BSE_RLOF"],
        "notes": "Has no weight column: take the weight from the binary's seed.",
        "status": "to_check",
    },
    "rates": {
        "row": "one double compact object included in the cosmic integration (see dco_mask)",
        "aliases": ["Rates_*"],
        "notes": "Added after the simulation by the cosmic-integration code, not by COMPAS. "
                 "The COMPAS group name encodes the star formation rate density parameters.",
        "status": "to_check",
    },
}


def _a(name, unit, seen_in=(VAN_SON,)):
    return {"name": name, "unit": unit, "seen_in": list(seen_in)}


def _col(dtype, unit, description, aliases=(), tier=1, expected_range=None, notes="",
         status="to_check"):
    return {"dtype": dtype, "unit": unit, "description": description, "aliases": list(aliases),
            "tier": tier, "expected_range": expected_range, "notes": notes, "status": status}


STANDARD_COLUMNS = {
    # ------------------------------------------------------------------------------------
    "systems": {
        "seed": _col("uint64", "",
            "Unique ID of the binary (the random seed it was evolved with). Links rows between "
            "groups.", [_a("SEED", "")]),
        "mass1_zams": _col("float64", "Msun",
            "Birth (zero-age main sequence, ZAMS) mass of star 1, the initially more massive "
            "star.", [_a("Mass@ZAMS(1)", "Msun")], expected_range=(0.01, 1000)),
        "mass2_zams": _col("float64", "Msun",
            "Birth (ZAMS) mass of star 2, the initially less massive star.",
            [_a("Mass@ZAMS(2)", "Msun")], expected_range=(0.01, 1000)),
        "metallicity_zams": _col("float64", "",
            "Birth metallicity Z: the mass fraction of elements heavier than helium. Both stars "
            "have the same Z.", [_a("Metallicity@ZAMS(1)", "")], expected_range=(1e-6, 0.1),
            notes="Solar is Z ~ 0.0142 (Asplund+2009) in recent COMPAS versions; older papers "
                  "use 0.02. Check which one your paper uses."),
        "semi_major_axis_zams": _col("float64", "AU",
            "Initial semi-major axis of the orbit.", [_a("SemiMajorAxis@ZAMS", "AU", ())],
            expected_range=(1e-3, 1e6),
            notes="Not in the tutorial file; added as tier 1 because it sets the initial "
                  "conditions. Some codes store the orbital period instead."),
        "stellar_type1_zams": _col("int32", "",
            "Stellar type of star 1 at birth, as a Hurley et al. (2000) code "
            "(1 = main-sequence star; 16 = chemically homogeneous star in COMPAS).",
            [_a("Stellar_Type@ZAMS(1)", "")], expected_range=(0, 19)),
        "stellar_type2_zams": _col("int32", "",
            "Stellar type of star 2 at birth (Hurley et al. 2000 code).",
            [_a("Stellar_Type@ZAMS(2)", "")], expected_range=(0, 19)),
    },
    # ------------------------------------------------------------------------------------
    "double_compact_objects": {
        "seed": _col("uint64", "", "Unique ID of the binary; the same as in `systems`.",
            [_a("SEED", "")]),
        "mass1_dco": _col("float64", "Msun",
            "Mass of the compact object (black hole or neutron star) that star 1 became.",
            [_a("Mass(1)", "Msun")], expected_range=(0.5, 500),
            notes="Star 1 is the initially more massive star, NOT necessarily the heavier "
                  "compact object. Use max(mass1_dco, mass2_dco) for the primary mass m1."),
        "mass2_dco": _col("float64", "Msun",
            "Mass of the compact object that star 2 became.", [_a("Mass(2)", "Msun")],
            expected_range=(0.5, 500)),
        "stellar_type1_dco": _col("int32", "",
            "Final stellar type of star 1 (Hurley et al. 2000 code): 13 = neutron star, "
            "14 = black hole.", [_a("Stellar_Type(1)", "")], expected_range=(13, 14)),
        "stellar_type2_dco": _col("int32", "",
            "Final stellar type of star 2 (13 = neutron star, 14 = black hole).",
            [_a("Stellar_Type(2)", "")], expected_range=(13, 14)),
        "metallicity_zams": _col("float64", "",
            "Birth metallicity Z of the binary (copied here so the table can be used on its "
            "own).", [_a("Metallicity@ZAMS(1)", "")], expected_range=(1e-6, 0.1)),
        "dco_formation_time": _col("float64", "Myr",
            "Time from the birth of the binary to the formation of the double compact object "
            "(the second supernova).", [_a("Time", "Myr")], expected_range=(0, 2e4)),
        "coalescence_time": _col("float64", "Myr",
            "Time from the formation of the double compact object to its merger by "
            "gravitational-wave emission. The delay time is dco_formation_time + "
            "coalescence_time.", [_a("Coalescence_Time", "Myr")], expected_range=(0, None),
            notes="Computed with Peters (1964); non-merging systems can have very large values."),
        "merges_hubble_time": _col("uint8", "",
            "1 if the double compact object merges within the age of the Universe (a Hubble "
            "time), else 0.", [_a("Merges_Hubble_Time", "")], expected_range=(0, 1),
            notes="Check whether the code compares the coalescence time or the full delay time "
                  "with the Hubble time."),
        "n_common_envelopes": _col("uint32", "",
            "Number of common-envelope events the binary went through. 0 means only stable mass "
            "transfer (or none).", [_a("CE_Event_Counter", "")], expected_range=(0, 20)),
        "optimistic_ce": _col("uint8", "",
            "1 if the binary survived a common envelope with a Hertzsprung-gap donor. Kept in "
            "the 'optimistic' CE assumption, removed in the 'pessimistic' one.",
            [_a("Optimistic_CE", "")], expected_range=(0, 1)),
        "immediate_rlof_after_ce": _col("uint8", "",
            "1 if a star filled its Roche lobe straight after a common envelope. These systems "
            "are usually treated as mergers and removed.", [_a("Immediate_RLOF>CE", "")],
            expected_range=(0, 1)),
        "mt_donor_history1": _col("str", "",
            "Stellar types of star 1 each time it was a mass-transfer donor, as a string of "
            "Hurley type codes (e.g. '2-4').", [_a("MT_Donor_Hist(1)", "")],
            notes="Stored as a byte string in COMPAS files."),
        "mt_donor_history2": _col("str", "", "The same as mt_donor_history1, for star 2.",
            [_a("MT_Donor_Hist(2)", "")]),
        "weight": _col("float64", "",
            "Statistical weight of the binary from adaptive importance sampling (e.g. "
            "STROOPWAFEL). Sum weights instead of counting rows.", [_a("mixture_weight", "")],
            expected_range=(0, None),
            notes="Not standard COMPAS output: added by the sampling code. A fairly sampled "
                  "dataset has no weight column (every weight is 1)."),
    },
    # ------------------------------------------------------------------------------------
    "mass_transfer": {
        "seed": _col("uint64", "", "Unique ID of the binary.", [_a("SEED", "")]),
        "mt_event_number": _col("uint32", "",
            "Number of this mass-transfer event within the binary's life (1 = first).",
            [_a("MT_Event_Counter", "")], expected_range=(0, 100)),
        "ce_after_mt": _col("uint8", "",
            "1 if this mass-transfer event ended in a common envelope (it was unstable).",
            [_a("CEE>MT", "")], expected_range=(0, 1)),
        "rlof1_after_mt": _col("uint8", "",
            "1 if star 1 still overflows its Roche lobe after this event.", [_a("RLOF(1)>MT", "")],
            expected_range=(0, 1)),
        "rlof2_after_mt": _col("uint8", "",
            "1 if star 2 still overflows its Roche lobe after this event.", [_a("RLOF(2)>MT", "")],
            expected_range=(0, 1)),
        "mass1_before_mt": _col("float64", "Msun", "Mass of star 1 just before this event.",
            [_a("Mass(1)<MT", "Msun")], expected_range=(0, 1000)),
        "mass1_after_mt": _col("float64", "Msun", "Mass of star 1 just after this event.",
            [_a("Mass(1)>MT", "Msun")], expected_range=(0, 1000)),
        "mass2_before_mt": _col("float64", "Msun", "Mass of star 2 just before this event.",
            [_a("Mass(2)<MT", "Msun")], expected_range=(0, 1000)),
        "mass2_after_mt": _col("float64", "Msun", "Mass of star 2 just after this event.",
            [_a("Mass(2)>MT", "Msun")], expected_range=(0, 1000)),
        "eccentricity_before_mt": _col("float64", "", "Orbital eccentricity just before this event.",
            [_a("Eccentricity<MT", "")], expected_range=(0, 1)),
        "eccentricity_after_mt": _col("float64", "", "Orbital eccentricity just after this event.",
            [_a("Eccentricity>MT", "")], expected_range=(0, 1)),
    },
    # ------------------------------------------------------------------------------------
    "rates": {
        "dco_mask": _col("bool", "",
            "One entry per row of `double_compact_objects`: True if that double compact object "
            "is included in the rates below.", [_a("DCOmask", "")],
            notes="The rows of merger_rate follow the True entries of dco_mask, in order."),
        "redshift_bin_edges": _col("float64", "",
            "Edges of the redshift bins of merger_rate (one more entry than merger_rate has "
            "columns).", [_a("redshifts", "")], expected_range=(0, 100)),
        "merger_rate": _col("float64", "Gpc^-3 yr^-1",
            "Merger rate density contributed by each double compact object (rows), averaged "
            "over each redshift bin (columns).", [_a("merger_rate", "Gpc^-3 yr^-1")],
            expected_range=(0, None)),
        "merger_rate_z0": _col("float64", "Gpc^-3 yr^-1",
            "Merger rate density contributed by each double compact object today (z = 0).",
            [_a("merger_rate_z0", "Gpc^-3 yr^-1")], expected_range=(0, None)),
    },
}

# Columns that GROWL adds to every double-compact-object table of a standardized file used for
# cosmic integration (growl_tools.standard_format.write_growl_file). Their names are the ones
# SSPC is pointed at.
DERIVED_COLUMNS = {
    "delay_time": _col("float64", "Myr",
        "Time from the birth of the binary to its merger: dco_formation_time + coalescence_time."),
    "metallicity": _col("float64", "", "Birth metallicity Z (copy of metallicity_zams)."),
    "formation_efficiency_per_solar_mass": _col("float64", "Msun^-1",
        "eta_i = w_i / (N_j * M_rep): how many systems like this one form per solar mass of star "
        "formation in this system's metallicity bin j. The metallicity bin edges are stored in "
        "the file (growl/metallicity_bin_edges) and a cosmic integration must use the same edges.",
        notes="Depends on the metallicity bins and on the sampling setup stored in the file's "
              "growl metadata."),
}


def iter_columns():
    """Yield (group, column, info) for every standard column."""
    for group, cols in STANDARD_COLUMNS.items():
        for name, info in cols.items():
            yield group, name, info


def alias_names(group, column):
    """Names a data file may use for this standard column: the standard name and its aliases."""
    return [column] + [a["name"] for a in STANDARD_COLUMNS[group][column]["aliases"]]


def group_names(group):
    """Names (or prefix patterns) a data file may use for this standard group."""
    return [group] + STANDARD_GROUPS[group]["aliases"]


def standard_columns_markdown():
    """Return the documentation page for the standard columns, as Markdown."""
    ref = REFERENCE_DATASET
    out = [
        "# GROWL standard columns",
        "",
        f"Version **{STANDARD_COLUMNS_VERSION}**. This page is generated from "
        "`src/growl_tools/standard_columns.py`; edit that file, then run "
        "`python -m growl_tools.standard_columns > docs/standard_columns.md`.",
        "",
        "The standard names are code-neutral. `1` and `2` are star labels (star 1 is the "
        "initially more massive star), `_zams` marks values at birth and `_dco` values at the "
        "formation of the double compact object. The names used in data files are listed as "
        "other names, with their unit and the datasets they were found in.",
        "",
        f"Tier-1 columns come from the reference dataset, {ref['name']}, `{ref['file']}`, "
        f"[doi:{ref['doi']}](https://doi.org/{ref['doi']}), plus the initial semi-major axis. "
        "Status `to_check` means drafted but not yet reviewed by a GROWL mentor.",
        "",
    ]

    def aliases_md(c):
        return "; ".join(f"`{a['name']}`" + (f" ({a['unit']})" if a["unit"] else "")
                         + (f" in {', '.join(a['seen_in'])}" if a["seen_in"] else "")
                         for a in c["aliases"])

    for group, cols in STANDARD_COLUMNS.items():
        g = STANDARD_GROUPS[group]
        out += [f"## `{group}`", "", f"One row = {g['row']}.", "",
                "Names in data files: " + ", ".join(f"`{a}`" for a in g["aliases"]) + ".", ""]
        if g["notes"]:
            out += [g["notes"], ""]
        out += ["| Column | Unit | Tier | Description | Names in data files | Notes | Status |",
                "|---|---|---|---|---|---|---|"]
        for name, c in cols.items():
            cells = [f"`{name}`", c["unit"] or "-", str(c["tier"]), c["description"],
                     aliases_md(c), c["notes"], c["status"]]
            out.append("| " + " | ".join(s.replace("|", "\\|") for s in cells) + " |")
        out.append("")
    out += [
        "## Columns added by GROWL",
        "",
        "Every double-compact-object table prepared for cosmic integration "
        "(`input_data/<name>`, see below) also has:",
        "",
        "| Column | Unit | Description | Notes | Status |",
        "|---|---|---|---|---|",
    ]
    for name, c in DERIVED_COLUMNS.items():
        cells = [f"`{name}`", c["unit"] or "-", c["description"], c["notes"], c["status"]]
        out.append("| " + " | ".join(s.replace("|", "\\|") for s in cells) + " |")
    out += [
        "",
        "## Layout of a file prepared for SSPC",
        "",
        "One HDF5 file per submodel, laid out so that SSPC (syntheticstellarpopconvolve) can use "
        "it directly as its input/output file:",
        "",
        "```",
        "input_data/<name>        pandas table (format='table'), one per sample, e.g. BBH, BHNS, BNS",
        "                         attrs['units']: JSON {column: unit}",
        "config/                  empty; SSPC stores its configuration here",
        "growl/                   attrs['metadata']: JSON (dataset, submodel, sampling setup, M_rep, ...)",
        "growl/metallicity_bin_edges   linear Z edges used for formation_efficiency_per_solar_mass",
        "growl/n_systems_per_bin       simulated binaries per metallicity bin (N_j)",
        "growl/mass_formed_per_bin     N_j * M_rep [Msun]",
        "output_data/             written by SSPC",
        "```",
        "",
        "In SSPC, point `data_column_dict` at `formation_efficiency_per_solar_mass` "
        "(`normalized_yield`), `delay_time` (Myr) and `metallicity`, and use "
        "`growl/metallicity_bin_edges` as the metallicity bin edges of the star formation "
        "history.",
    ]
    return "\n".join(out)


if __name__ == "__main__":
    print(standard_columns_markdown())
