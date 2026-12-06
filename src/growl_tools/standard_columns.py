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

VAN_SON = "vanson-2023-sfrd"  # the dataset folder of the tutorial file

# Group aliases ending in "*" are matched by prefix (the COMPAS Rates group name encodes the
# star formation history parameters used for that cosmic integration).
STANDARD_GROUPS = {
    "systems": {
        "row": "one simulated binary (every binary that was evolved, whatever its outcome)",
        "aliases": ["BSE_System_Parameters", "SystemParameters"],
        "notes": "Needed to know how many binaries were simulated, and so for the formation "
        "efficiency. 'SystemParameters' is the older COMPAS name "
        "(seen in vanson-2022-weightymatter).",
        "optional": False,
        "status": "to_check",
    },
    "double_compact_objects": {
        "row": "one binary that formed a double compact object (BH+BH, BH+NS or NS+NS)",
        "aliases": ["BSE_Double_Compact_Objects", "DoubleCompactObjects", "doubleCompactObjects"],
        "notes": "'DoubleCompactObjects' is the older COMPAS name (seen in "
        "vanson-2022-weightymatter); 'doubleCompactObjects' is the legacy COMPAS name.",
        "optional": False,
        "status": "to_check",
    },
    "mass_transfer": {
        "row": "one time step during mass transfer (Roche-lobe overflow); a binary can have thousands of rows",
        "aliases": ["BSE_RLOF"],
        "notes": "Optional: many published files do not include it. Default COMPAS output writes "
        "one row per time step of mass transfer, not one per mass-transfer episode (see "
        "mt_episode_number). Has no weight column: take the weight from the binary's seed.",
        "optional": True,
        "status": "to_check",
    },
    "common_envelopes": {
        "row": "one common-envelope event; a binary can have several rows",
        "aliases": ["BSE_Common_Envelopes", "CommonEnvelopes"],
        "notes": "Optional: many published files do not include it. growl-standardize uses it to "
        "compute n_common_envelopes, optimistic_ce and immediate_rlof_after_ce for each "
        "double compact object. 'CommonEnvelopes' is an older COMPAS name (seen in "
        "riley-2021-che).",
        "optional": True,
        "status": "to_check",
    },
    "supernovae": {
        "row": "one supernova; a binary can have two rows",
        "aliases": ["BSE_Supernovae", "Supernovae"],
        "notes": "Optional: many published files do not include it. In the column names, '_sn' "
        "refers to the star that exploded and '_cp' to its companion. 'Supernovae' is an "
        "older COMPAS name (seen in riley-2021-che).",
        "optional": True,
        "status": "to_check",
    },
    "rates": {
        "row": "one double compact object included in the cosmic integration (see dco_mask)",
        "aliases": ["Rates_*"],
        "notes": "Optional: most data files do not have pre-computed rates. They are added "
        "after the simulation by the authors' cosmic-integration code, not by COMPAS; "
        "the COMPAS group name encodes the star formation history parameters used. If "
        "a file has them, they are a published answer to check our own cosmic "
        "integration against (Task 8).",
        "optional": True,
        "status": "to_check",
    },
}


def _a(name, unit, seen_in=(VAN_SON,)):
    return {"name": name, "unit": unit, "seen_in": list(seen_in)}


LEGACY = "broekgaarden-2022-dcorates"  # legacy COMPAS (pre-v02) output


def _col(dtype, unit, description, aliases=(), tier=1, expected_range=None, notes="", status="to_check"):
    return {
        "dtype": dtype,
        "unit": unit,
        "description": description,
        "aliases": list(aliases),
        "tier": tier,
        "expected_range": expected_range,
        "notes": notes,
        "status": status,
    }


STANDARD_COLUMNS = {
    # ------------------------------------------------------------------------------------
    "systems": {
        "seed": _col(
            "uint64",
            "",
            "Unique ID of the binary (the random seed it was evolved with). Links rows between groups.",
            [_a("SEED", "")],
        ),
        "mass1_zams": _col(
            "float64",
            "Msun",
            "Birth (zero-age main sequence, ZAMS) mass of star 1, the initially more massive star.",
            [_a("Mass@ZAMS(1)", "Msun"), _a("M1ZAMS", "Msun", (LEGACY,))],
            expected_range=(0.01, 1000),
        ),
        "mass2_zams": _col(
            "float64",
            "Msun",
            "Birth (ZAMS) mass of star 2, the initially less massive star.",
            [_a("Mass@ZAMS(2)", "Msun"), _a("M2ZAMS", "Msun", (LEGACY,))],
            expected_range=(0.01, 1000),
        ),
        "metallicity_zams": _col(
            "float64",
            "",
            "Birth metallicity Z: the mass fraction of elements heavier than helium. Both stars have the same Z.",
            [_a("Metallicity@ZAMS(1)", ""), _a("Metallicity1", "", (LEGACY,))],
            expected_range=(1e-6, 0.1),
            notes="Solar is Z ~ 0.0142 (Asplund+2009) in recent COMPAS versions; older papers "
            "use 0.02. Check which one your paper uses.",
        ),
        "semi_major_axis_zams": _col(
            "float64",
            "AU",
            "Initial semi-major axis of the orbit.",
            [_a("SemiMajorAxis@ZAMS", "AU", ()), _a("separationInitial", "AU", (LEGACY,))],
            expected_range=(1e-3, 1e6),
            notes="Not in the tutorial file; added as tier 1 because it sets the initial "
            "conditions. Some codes store the orbital period instead.",
        ),
        "eccentricity_zams": _col(
            "float64",
            "",
            "Initial eccentricity of the orbit.",
            [_a("Eccentricity@ZAMS", "", ())],
            expected_range=(0, 1),
        ),
        "weight": _col(
            "float64",
            "",
            "Statistical weight of the binary from adaptive importance sampling, stored per simulated binary.",
            [_a("mixture_weight", "", ()), _a("weight", "", (LEGACY,))],
            tier=2,
            expected_range=(0, None),
            notes="Some files store the sampling weight per simulated binary instead of (or as "
            "well as) in the double-compact-object table.",
        ),
        "stellar_type1_zams": _col(
            "int32",
            "",
            "Stellar type of star 1 at birth, as a Hurley et al. (2000) code "
            "(1 = main-sequence star; 16 = chemically homogeneous star in COMPAS).",
            [_a("Stellar_Type@ZAMS(1)", "")],
            expected_range=(0, 19),
        ),
        "stellar_type2_zams": _col(
            "int32",
            "",
            "Stellar type of star 2 at birth (Hurley et al. 2000 code).",
            [_a("Stellar_Type@ZAMS(2)", "")],
            expected_range=(0, 19),
        ),
        # --- further columns of default COMPAS output (v03.29.02) ---
        "che_on_ms1": _col(
            "uint8",
            "",
            "Flag to indicate whether the star evolved as a CH star for its entire MS lifetime.",
            [_a("CH_on_MS(1)", "", ())],
            tier=2,
        ),
        "che_on_ms2": _col(
            "uint8",
            "",
            "Flag to indicate whether the star evolved as a CH star for its entire MS lifetime.",
            [_a("CH_on_MS(2)", "", ())],
            tier=2,
        ),
        "equilibrated_at_birth": _col(
            "uint8",
            "",
            "Flag to indicate whether stars had masses equilibrated and orbit circularised at birth due to Roche lobe overflow.",
            [_a("Equilibrated_At_Birth", "", ())],
            tier=2,
        ),
        "error": _col(
            "int32",
            "",
            "Error number (if error condition exists, else 0). Refer to the COMPAS documentation for possible values.",
            [_a("Error", "", ())],
            tier=2,
        ),
        "evolution_status": _col(
            "int32",
            "",
            "Final evolution status. Refer to the COMPAS documentation for possible values.",
            [_a("Evolution_Status", "", ())],
            tier=2,
        ),
        "merger": _col(
            "uint8",
            "",
            "Flag to indicate the stars merged (were touching) during evolution.",
            [_a("Merger", "", ())],
            tier=2,
        ),
        "merger_at_birth": _col(
            "uint8",
            "",
            "Flag to indicate the stars merged (were touching) at birth.",
            [_a("Merger_At_Birth", "", ())],
            tier=2,
        ),
        "metallicity2_zams": _col("float64", "", "ZAMS Metallicity.", [_a("Metallicity@ZAMS(2)", "", ())], tier=2),
        "omega1_zams": _col("float64", "Hz", "Angular frequency at ZAMS.", [_a("Omega@ZAMS(1)", "Hz", ())], tier=2),
        "omega2_zams": _col("float64", "Hz", "Angular frequency at ZAMS.", [_a("Omega@ZAMS(2)", "Hz", ())], tier=2),
        "po_ce_alpha": _col(
            "float64", "", "Value of program option --common-envelope-alpha", [_a("PO_CE_Alpha", "", ())], tier=2
        ),
        "po_ce_formalism": _col(
            "int32",
            "",
            "Value of the program option --common-envelope-formalism, as an integer code.",
            [_a("PO_CE_Formalism", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "po_lbv_factor": _col(
            "float64",
            "",
            "Value of program option --luminous-blue-variable-multiplier",
            [_a("PO_LBV_Factor", "", ())],
            tier=2,
        ),
        "po_sigma_kick_ccsn_bh": _col(
            "float64",
            "km s^-1",
            "Value of program option --kick-magnitude-sigma-CCSN-BH",
            [_a("PO_Sigma_Kick_CCSN_BH", "km s^-1", ())],
            tier=2,
        ),
        "po_sigma_kick_ccsn_ns": _col(
            "float64",
            "km s^-1",
            "Value of program option --kick-magnitude-sigma-CCSN-NS",
            [_a("PO_Sigma_Kick_CCSN_NS", "km s^-1", ())],
            tier=2,
        ),
        "po_sigma_kick_ecsn": _col(
            "float64",
            "km s^-1",
            "Value of program option --kick-magnitude-sigma-ECSN",
            [_a("PO_Sigma_Kick_ECSN", "km s^-1", ())],
            tier=2,
        ),
        "po_sigma_kick_ussn": _col(
            "float64",
            "km s^-1",
            "Value of program option --kick-magnitude-sigma-USSN",
            [_a("PO_Sigma_Kick_USSN", "km s^-1", ())],
            tier=2,
        ),
        "po_wr_factor": _col(
            "float64", "", "Value of program option --wolf-rayet-multiplier", [_a("PO_WR_Factor", "", ())], tier=2
        ),
        "record_type": _col(
            "uint32",
            "",
            "COMPAS record type of this row (which kind of record was written).",
            [_a("Record_Type", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "sn_kick_magnitude_random_number1": _col(
            "float64",
            "",
            "Random number for drawing the supernova kick magnitude (if required). Supplied by user in grid file, default = random number drawn from [0..1).",
            [_a("SN_Kick_Magnitude_Random_Number(1)", "", ())],
            tier=2,
        ),
        "sn_kick_magnitude_random_number2": _col(
            "float64",
            "",
            "Random number for drawing the supernova kick magnitude (if required). Supplied by user in grid file, default = random number drawn from [0..1).",
            [_a("SN_Kick_Magnitude_Random_Number(2)", "", ())],
            tier=2,
        ),
        "stellar_type1_final": _col(
            "int32", "", "Stellar type (per Hurley2000).", [_a("Stellar_Type(1)", "", ())], tier=2
        ),
        "stellar_type2_final": _col(
            "int32", "", "Stellar type (per Hurley2000).", [_a("Stellar_Type(2)", "", ())], tier=2
        ),
        "unbound": _col(
            "uint8",
            "",
            "Flag to indicate the binary is unbound (or has become unbound after a supernova event).",
            [_a("Unbound", "", ())],
            tier=2,
        ),
    },
    # ------------------------------------------------------------------------------------
    "double_compact_objects": {
        "seed": _col("uint64", "", "Unique ID of the binary; the same as in `systems`.", [_a("SEED", "")]),
        "mass1_dco": _col(
            "float64",
            "Msun",
            "Mass of the compact object (black hole or neutron star) that star 1 became.",
            [_a("Mass(1)", "Msun"), _a("M1", "Msun", (LEGACY,))],
            expected_range=(0.5, 500),
            notes="Star 1 is the initially more massive star, NOT necessarily the heavier "
            "compact object. Use max(mass1_dco, mass2_dco) for the primary mass m1.",
        ),
        "mass2_dco": _col(
            "float64",
            "Msun",
            "Mass of the compact object that star 2 became.",
            [_a("Mass(2)", "Msun"), _a("M2", "Msun", (LEGACY,))],
            expected_range=(0.5, 500),
        ),
        "stellar_type1_dco": _col(
            "int32",
            "",
            "Final stellar type of star 1 (Hurley et al. 2000 code): 13 = neutron star, 14 = black hole.",
            [_a("Stellar_Type(1)", ""), _a("stellarType1", "", (LEGACY,))],
            expected_range=(13, 14),
        ),
        "stellar_type2_dco": _col(
            "int32",
            "",
            "Final stellar type of star 2 (13 = neutron star, 14 = black hole).",
            [_a("Stellar_Type(2)", ""), _a("stellarType2", "", (LEGACY,))],
            expected_range=(13, 14),
        ),
        "metallicity_zams": _col(
            "float64",
            "",
            "Birth metallicity Z of the binary (copied here so the table can be used on its own).",
            [_a("Metallicity@ZAMS(1)", ""), _a("Metallicity1", "", (LEGACY,))],
            expected_range=(1e-6, 0.1),
            notes="Most files store the metallicity only in `systems`; growl-standardize then "
            "copies it here, matching rows on `seed`.",
        ),
        "dco_formation_time": _col(
            "float64",
            "Myr",
            "Time from the birth of the binary to the formation of the double compact object (the second supernova).",
            [_a("Time", "Myr"), _a("tform", "Myr", (LEGACY,))],
            expected_range=(0, 2e4),
        ),
        "coalescence_time": _col(
            "float64",
            "Myr",
            "Time from the formation of the double compact object to its merger by "
            "gravitational-wave emission. The delay time is dco_formation_time + "
            "coalescence_time.",
            [_a("Coalescence_Time", "Myr"), _a("tc", "Myr", (LEGACY,))],
            expected_range=(0, None),
            notes="Computed with Peters (1964); non-merging systems can have very large values.",
        ),
        "delay_time": _col(
            "float64",
            "Myr",
            "Time from the birth of the binary to the merger of the double compact object: "
            "dco_formation_time + coalescence_time.",
            [],
            expected_range=(0, None),
            notes="COMPAS does not store it; growl-standardize computes it as dco_formation_time "
            "+ coalescence_time when a file does not have it.",
        ),
        "semi_major_axis_dco": _col(
            "float64",
            "AU",
            "Semi-major axis of the orbit when the double compact object forms.",
            [_a("SemiMajorAxis@DCO", "AU", ()), _a("separationDCOFormation", "AU", (LEGACY,))],
            expected_range=(0, None),
        ),
        "eccentricity_dco": _col(
            "float64",
            "",
            "Eccentricity of the orbit when the double compact object forms.",
            [_a("Eccentricity@DCO", "", ())],
            expected_range=(0, 1),
        ),
        "merges_hubble_time": _col(
            "uint8",
            "",
            "1 if the double compact object merges within the age of the Universe (a Hubble time), else 0.",
            [_a("Merges_Hubble_Time", ""), _a("mergesInHubbleTimeFlag", "", (LEGACY,))],
            expected_range=(0, 1),
            notes="Check whether the code compares the coalescence time or the full delay time with the Hubble time.",
        ),
        "n_common_envelopes": _col(
            "uint32",
            "",
            "Number of common-envelope events the binary went through. 0 means only stable mass transfer (or none).",
            [_a("CE_Event_Counter", "")],
            expected_range=(0, 20),
        ),
        "optimistic_ce": _col(
            "uint8",
            "",
            "1 if the binary survived a common envelope with a Hertzsprung-gap donor. Kept in "
            "the 'optimistic' CE assumption, removed in the 'pessimistic' one.",
            [_a("Optimistic_CE", ""), _a("optimisticCEFlag", "", (LEGACY,))],
            expected_range=(0, 1),
        ),
        "immediate_rlof_after_ce": _col(
            "uint8",
            "",
            "1 if a star filled its Roche lobe straight after a common envelope. These systems "
            "are usually treated as mergers and removed.",
            [_a("Immediate_RLOF>CE", "")],
            expected_range=(0, 1),
        ),
        "mt_donor_history1": _col(
            "str",
            "",
            "Stellar types of star 1 each time it was a mass-transfer donor, as a string of "
            "Hurley type codes (e.g. '2-4').",
            [_a("MT_Donor_Hist(1)", "")],
            tier=2,
            notes="Not in default COMPAS output (added for the van Son et al. files). Stored as a byte string.",
        ),
        "mt_donor_history2": _col(
            "str", "", "The same as mt_donor_history1, for star 2.", [_a("MT_Donor_Hist(2)", "")], tier=2
        ),
        "weight": _col(
            "float64",
            "",
            "Statistical weight of the binary from adaptive importance sampling (e.g. "
            "STROOPWAFEL). Sum weights instead of counting rows.",
            [_a("mixture_weight", ""), _a("weight", "", (LEGACY,))],
            expected_range=(0, None),
            notes="Not standard COMPAS output: added by the sampling code. A fairly sampled "
            "dataset has no weight column (every weight is 1). If the weight is only in "
            "`systems`, growl-standardize copies it here, matching rows on `seed`.",
        ),
        # --- further columns of default COMPAS output (v03.29.02) ---
        "record_type": _col(
            "uint32",
            "",
            "COMPAS record type of this row (which kind of record was written).",
            [_a("Record_Type", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "recycled_ns1": _col(
            "uint8",
            "",
            "Flag to indicate whether the object was a recycled neutron star at any time prior to the current timestep (was a neutron star accreting mass).",
            [_a("Recycled_NS(1)", "", ())],
            tier=2,
        ),
        "recycled_ns2": _col(
            "uint8",
            "",
            "Flag to indicate whether the object was a recycled neutron star at any time prior to the current timestep (was a neutron star accreting mass).",
            [_a("Recycled_NS(2)", "", ())],
            tier=2,
        ),
    },
    # ------------------------------------------------------------------------------------
    "mass_transfer": {
        "seed": _col("uint64", "", "Unique ID of the binary.", [_a("SEED", "")]),
        "mt_event_number": _col(
            "uint32",
            "",
            "Running number of this row within the binary, starting at 1 (the COMPAS counter). "
            "It counts rows, which can be time steps (e.g. COMPAS v03.29.02 default output) or "
            "mass-transfer episodes, depending on the version and settings.",
            [_a("MT_Event_Counter", "")],
            expected_range=(0, None),
            notes="The COMPAS documentation describes it as the number of Roche-lobe overflow "
            "episodes, but in the files we checked it always equals the row number. Use "
            "mt_episode_number for episodes.",
        ),
        "mt_episode_number": _col(
            "uint32",
            "",
            "Number of the mass-transfer episode this row belongs to, starting at 1 for each "
            "binary. A new episode starts when the stellar type of either star or the donor "
            "changes; a short pause in mass transfer does not start a new episode (see "
            "growl_tools.derive.mt_episode_numbers).",
            [],
            tier=2,
            expected_range=(0, None),
            notes="Not stored by COMPAS: computed by growl-standardize when the file has the "
            "stellar types and RLOF flags of each row.",
        ),
        "time_before_mt": _col(
            "float64",
            "Myr",
            "Time since ZAMS at the start of this row.",
            [_a("Time<MT", "Myr", ())],
            tier=2,
            expected_range=(0, 2e5),
        ),
        "time_after_mt": _col(
            "float64",
            "Myr",
            "Time since ZAMS at the end of this row.",
            [_a("Time>MT", "Myr", ())],
            tier=2,
            expected_range=(0, 2e5),
        ),
        "stellar_type1_before_mt": _col(
            "int32",
            "",
            "Stellar type of star 1 at the start of this row.",
            [_a("Stellar_Type(1)<MT", "", ())],
            tier=2,
            expected_range=(0, 19),
        ),
        "stellar_type2_before_mt": _col(
            "int32",
            "",
            "Stellar type of star 2 at the start of this row.",
            [_a("Stellar_Type(2)<MT", "", ())],
            tier=2,
            expected_range=(0, 19),
        ),
        "stellar_type1_after_mt": _col(
            "int32",
            "",
            "Stellar type of star 1 at the end of this row.",
            [_a("Stellar_Type(1)>MT", "", ())],
            tier=2,
            expected_range=(0, 19),
        ),
        "stellar_type2_after_mt": _col(
            "int32",
            "",
            "Stellar type of star 2 at the end of this row.",
            [_a("Stellar_Type(2)>MT", "", ())],
            tier=2,
            expected_range=(0, 19),
        ),
        "rlof1_before_mt": _col(
            "uint8",
            "",
            "1 if star 1 overflows its Roche lobe at the start of this row.",
            [_a("RLOF(1)<MT", "", ())],
            tier=2,
            expected_range=(0, 1),
        ),
        "rlof2_before_mt": _col(
            "uint8",
            "",
            "1 if star 2 overflows its Roche lobe at the start of this row.",
            [_a("RLOF(2)<MT", "", ())],
            tier=2,
            expected_range=(0, 1),
        ),
        "ce_after_mt": _col(
            "uint8",
            "",
            "1 if this mass-transfer event ended in a common envelope (it was unstable).",
            [_a("CEE>MT", "")],
            expected_range=(0, 1),
        ),
        "rlof1_after_mt": _col(
            "uint8",
            "",
            "1 if star 1 still overflows its Roche lobe after this event.",
            [_a("RLOF(1)>MT", "")],
            expected_range=(0, 1),
        ),
        "rlof2_after_mt": _col(
            "uint8",
            "",
            "1 if star 2 still overflows its Roche lobe after this event.",
            [_a("RLOF(2)>MT", "")],
            expected_range=(0, 1),
        ),
        "mass1_before_mt": _col(
            "float64",
            "Msun",
            "Mass of star 1 just before this event.",
            [_a("Mass(1)<MT", "Msun")],
            expected_range=(0, 1000),
        ),
        "mass1_after_mt": _col(
            "float64",
            "Msun",
            "Mass of star 1 just after this event.",
            [_a("Mass(1)>MT", "Msun")],
            expected_range=(0, 1000),
        ),
        "mass2_before_mt": _col(
            "float64",
            "Msun",
            "Mass of star 2 just before this event.",
            [_a("Mass(2)<MT", "Msun")],
            expected_range=(0, 1000),
        ),
        "mass2_after_mt": _col(
            "float64",
            "Msun",
            "Mass of star 2 just after this event.",
            [_a("Mass(2)>MT", "Msun")],
            expected_range=(0, 1000),
        ),
        "eccentricity_before_mt": _col(
            "float64",
            "",
            "Orbital eccentricity just before this event.",
            [_a("Eccentricity<MT", "")],
            expected_range=(0, 1),
        ),
        "eccentricity_after_mt": _col(
            "float64",
            "",
            "Orbital eccentricity just after this event.",
            [_a("Eccentricity>MT", "")],
            expected_range=(0, None),
            notes="Values above 1, together with a negative semi-major axis, mean that the orbit "
            "is unbound: the binary was disrupted, e.g. by a supernova in the same time "
            "step as a common envelope.",
        ),
        # --- further columns of default COMPAS output (v03.29.02) ---
        "mass_transfer_efficiency_beta": _col(
            "float64",
            "",
            "Mass transfer efficiency: the fraction of the mass lost by the donor that is accreted by the companion.",
            [_a("Beta", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "mass_transfer_rate_donor": _col(
            "float64",
            "Msun Myr^-1",
            "The rate at which mass is lost from the donor (M_\\odot/yr)",
            [_a("MassTransferRateDonor", "Msun Myr^-1", ())],
            tier=2,
        ),
        "mass_transfer_timescale": _col(
            "int32",
            "",
            "Timescale on which the mass transfer proceeds, as an integer code (e.g. nuclear, thermal, dynamical).",
            [_a("MassTransferTimescale", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "merger": _col(
            "uint8",
            "",
            "Flag to indicate the stars merged (were touching) during evolution.",
            [_a("Merger", "", ())],
            tier=2,
        ),
        "radius1_before_mt": _col(
            "float64", "Rsun", "Radius of the primary at the onset of RLOF.", [_a("Radius(1)<MT", "Rsun", ())], tier=2
        ),
        "radius1_after_mt": _col(
            "float64", "Rsun", "Radius of the primary immediately after RLOF.", [_a("Radius(1)>MT", "Rsun", ())], tier=2
        ),
        "radius1_rl_ratio_step_start": _col(
            "float64",
            "",
            "Ratio of star 1 radius to its RL, at the beginning of the timestep.",
            [_a("Radius(1)|RL<step", "", ())],
            tier=2,
        ),
        "radius1_rl_ratio_step_end": _col(
            "float64",
            "",
            "Ratio of star 1 radius to its RL, at the end of the timestep.",
            [_a("Radius(1)|RL>step", "", ())],
            tier=2,
        ),
        "radius2_before_mt": _col(
            "float64", "Rsun", "Radius of the secondary at the onset of RLOF.", [_a("Radius(2)<MT", "Rsun", ())], tier=2
        ),
        "radius2_after_mt": _col(
            "float64",
            "Rsun",
            "Radius of the secondary immediately after RLOF.",
            [_a("Radius(2)>MT", "Rsun", ())],
            tier=2,
        ),
        "radius2_rl_ratio_step_start": _col(
            "float64",
            "",
            "Ratio of star 2 radius to its RL, at the beginning of the timestep.",
            [_a("Radius(2)|RL<step", "", ())],
            tier=2,
        ),
        "radius2_rl_ratio_step_end": _col(
            "float64",
            "",
            "Ratio of star 2 radius to its RL, at the end of the timestep.",
            [_a("Radius(2)|RL>step", "", ())],
            tier=2,
        ),
        "record_type": _col(
            "uint32",
            "",
            "COMPAS record type of this row (which kind of record was written).",
            [_a("Record_Type", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "semi_major_axis_before_mt": _col(
            "float64",
            "AU",
            "Semi-major Axis at the onset of RLOF.",
            [_a("SemiMajorAxis<MT", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU.",
        ),
        "semi_major_axis_after_mt": _col(
            "float64",
            "AU",
            "Semi-major Axis immediately after RLOF.",
            [_a("SemiMajorAxis>MT", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU.",
        ),
        "zeta_hurley1": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Hurley2000 using core mass.",
            [_a("Zeta_Hurley(1)", "", ())],
            tier=2,
        ),
        "zeta_hurley2": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Hurley2000 using core mass.",
            [_a("Zeta_Hurley(2)", "", ())],
            tier=2,
        ),
        "zeta_hurley_he1": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Hurley2000 using He core mass.",
            [_a("Zeta_Hurley_He(1)", "", ())],
            tier=2,
        ),
        "zeta_hurley_he2": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Hurley2000 using He core mass.",
            [_a("Zeta_Hurley_He(2)", "", ())],
            tier=2,
        ),
        "zeta_soberman1": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Soberman1997 using core mass.",
            [_a("Zeta_Soberman(1)", "", ())],
            tier=2,
        ),
        "zeta_soberman2": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Soberman1997 using core mass.",
            [_a("Zeta_Soberman(2)", "", ())],
            tier=2,
        ),
        "zeta_soberman_he1": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Soberman1997 using He core mass.",
            [_a("Zeta_Soberman_He(1)", "", ())],
            tier=2,
        ),
        "zeta_soberman_he2": _col(
            "float64",
            "",
            "Adiabatic exponent calculated per Soberman1997 using He core mass.",
            [_a("Zeta_Soberman_He(2)", "", ())],
            tier=2,
        ),
    },
    # ------------------------------------------------------------------------------------
    # ------------------------------------------------------------------------------------
    "common_envelopes": {
        "seed": _col("uint64", "", "Unique ID of the binary.", [_a("SEED", "", ())]),
        "be_fixed1": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated using a fixed lambda parameter.",
            [_a("BE_Fixed(1)", "erg", ())],
            tier=2,
        ),
        "be_fixed2": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated using a fixed lambda parameter.",
            [_a("BE_Fixed(2)", "erg", ())],
            tier=2,
        ),
        "be_kruckow1": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated using the fit by Vigna-Gomez2018 to Kruckow2016. Calculated using alpha = OPTIONS\u2192CommonEnvelopeSlopeKruckow().",
            [_a("BE_Kruckow(1)", "erg", ())],
            tier=2,
        ),
        "be_kruckow2": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated using the fit by Vigna-Gomez2018 to Kruckow2016. Calculated using alpha = OPTIONS\u2192CommonEnvelopeSlopeKruckow().",
            [_a("BE_Kruckow(2)", "erg", ())],
            tier=2,
        ),
        "be_loveridge1": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated as per Loveridge2011.",
            [_a("BE_Loveridge(1)", "erg", ())],
            tier=2,
        ),
        "be_loveridge2": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated as per Loveridge2011.",
            [_a("BE_Loveridge(2)", "erg", ())],
            tier=2,
        ),
        "be_loveridge_winds1": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated as per Webbink1984 & Loveridge2011 including winds.",
            [_a("BE_Loveridge_Winds(1)", "erg", ())],
            tier=2,
        ),
        "be_loveridge_winds2": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated as per Webbink1984 & Loveridge2011 including winds.",
            [_a("BE_Loveridge_Winds(2)", "erg", ())],
            tier=2,
        ),
        "be_nanjing1": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated as per the COMPAS documentation.",
            [_a("BE_Nanjing(1)", "erg", ())],
            tier=2,
        ),
        "be_nanjing2": _col(
            "float64",
            "erg",
            "Absolute value of the envelope binding energy calculated as per the COMPAS documentation.",
            [_a("BE_Nanjing(2)", "erg", ())],
            tier=2,
        ),
        "binding_energy1_before_ce": _col(
            "float64",
            "erg",
            "Absolute value of the binding energy at the onset of unstable RLOF leading to the CE.",
            [_a("Binding_Energy<CE(1)", "erg", ())],
            tier=2,
        ),
        "binding_energy2_before_ce": _col(
            "float64",
            "erg",
            "Absolute value of the binding energy at the onset of unstable RLOF leading to the CE.",
            [_a("Binding_Energy<CE(2)", "erg", ())],
            tier=2,
        ),
        "ce_event_number": _col(
            "uint32", "", "The number of common envelope events.", [_a("CE_Event_Counter", "", ())], tier=2
        ),
        "double_core_ce": _col(
            "uint8", "", "Flag to indicate double-core common envelope.", [_a("Double_Core_CE", "", ())], tier=2
        ),
        "eccentricity_before_ce": _col(
            "float64",
            "",
            "Eccentricity at the onset of RLOF leading to the CE.",
            [_a("Eccentricity<CE", "", ())],
            tier=2,
        ),
        "eccentricity_after_ce": _col(
            "float64",
            "",
            "Eccentricity immediately following common envelope event.",
            [_a("Eccentricity>CE", "", ())],
            tier=2,
        ),
        "immediate_rlof_after_ce": _col(
            "uint8",
            "",
            "Flag to indicate if either star overflows its Roche lobe immediately following common envelope event.",
            [_a("Immediate_RLOF>CE", "", ())],
            tier=2,
        ),
        "lambda1_at_ce": _col(
            "float64",
            "",
            "Common-envelope lambda parameter calculated at the unstable RLOF leading to the CE.",
            [_a("Lambda@CE(1)", "", ())],
            tier=2,
        ),
        "lambda2_at_ce": _col(
            "float64",
            "",
            "Common-envelope lambda parameter calculated at the unstable RLOF leading to the CE.",
            [_a("Lambda@CE(2)", "", ())],
            tier=2,
        ),
        "lambda_convective1": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 1, computed from the mass of its convective envelope.",
            [_a("Lambda_Convective(1)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_convective2": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 2, computed from the mass of its convective envelope.",
            [_a("Lambda_Convective(2)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_fixed1": _col(
            "float64",
            "",
            "Universal common envelope lambda parameter specified by the user (program option --common-envelope-lambda).",
            [_a("Lambda_Fixed(1)", "", ())],
            tier=2,
        ),
        "lambda_fixed2": _col(
            "float64",
            "",
            "Universal common envelope lambda parameter specified by the user (program option --common-envelope-lambda).",
            [_a("Lambda_Fixed(2)", "", ())],
            tier=2,
        ),
        "lambda_kruckow1": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 1, computed with the Kruckow et al. (2016) fit.",
            [_a("Lambda_Kruckow(1)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_kruckow2": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 2, computed with the Kruckow et al. (2016) fit.",
            [_a("Lambda_Kruckow(2)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_loveridge1": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 1, computed with the Loveridge et al. (2011) fit.",
            [_a("Lambda_Loveridge(1)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_loveridge2": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 2, computed with the Loveridge et al. (2011) fit.",
            [_a("Lambda_Loveridge(2)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_loveridge_winds1": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 1, computed with the Loveridge et al. (2011) fit including winds.",
            [_a("Lambda_Loveridge_Winds(1)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_loveridge_winds2": _col(
            "float64",
            "",
            "Common-envelope lambda parameter of star 2, computed with the Loveridge et al. (2011) fit including winds.",
            [_a("Lambda_Loveridge_Winds(2)", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "lambda_nanjing1": _col(
            "float64",
            "",
            "Envelope binding energy parameter lambda calculated as per the COMPAS documentation.",
            [_a("Lambda_Nanjing(1)", "", ())],
            tier=2,
        ),
        "lambda_nanjing2": _col(
            "float64",
            "",
            "Envelope binding energy parameter lambda calculated as per the COMPAS documentation.",
            [_a("Lambda_Nanjing(2)", "", ())],
            tier=2,
        ),
        "luminosity1_before_ce": _col(
            "float64",
            "Lsun",
            "Luminosity at the onset of unstable RLOF leading to the CE.",
            [_a("Luminosity<CE(1)", "Lsun", ())],
            tier=2,
        ),
        "luminosity2_before_ce": _col(
            "float64",
            "Lsun",
            "Luminosity at the onset of unstable RLOF leading to the CE.",
            [_a("Luminosity<CE(2)", "Lsun", ())],
            tier=2,
        ),
        "mt_history": _col(
            "int32",
            "",
            "Indicator of mass transfer history for the binary. Will be printed as one of:.. list-table:: :widths: 35 5 :header-rows: 0 :class: aligned-text",
            [_a("MT_History", "", ())],
            tier=2,
        ),
        "mass1_before_ce": _col(
            "float64",
            "Msun",
            "Mass of the primary star immediately prior to common envelope event.",
            [_a("Mass(1)<CE", "Msun", ())],
            tier=2,
        ),
        "mass1_after_ce": _col(
            "float64",
            "Msun",
            "Mass of the primary star immediately following common envelope event.",
            [_a("Mass(1)>CE", "Msun", ())],
            tier=2,
        ),
        "mass2_before_ce": _col(
            "float64",
            "Msun",
            "Mass of the secondary star immediately prior to common envelope event.",
            [_a("Mass(2)<CE", "Msun", ())],
            tier=2,
        ),
        "mass2_after_ce": _col(
            "float64",
            "Msun",
            "Mass of the secondary star immediately following common envelope event.",
            [_a("Mass(2)>CE", "Msun", ())],
            tier=2,
        ),
        "mass_convective_env1": _col(
            "float64",
            "Msun",
            "Envelope mass calculated using Picker2024.",
            [_a("Mass_Convective_Env(1)", "Msun", ())],
            tier=2,
        ),
        "mass_convective_env2": _col(
            "float64",
            "Msun",
            "Envelope mass calculated using Picker2024.",
            [_a("Mass_Convective_Env(2)", "Msun", ())],
            tier=2,
        ),
        "mass_env1": _col(
            "float64", "Msun", "Envelope mass calculated using Hurley2000.", [_a("Mass_Env(1)", "Msun", ())], tier=2
        ),
        "mass_env2": _col(
            "float64", "Msun", "Envelope mass calculated using Hurley2000.", [_a("Mass_Env(2)", "Msun", ())], tier=2
        ),
        "merger": _col(
            "uint8",
            "",
            "Flag to indicate the stars merged (were touching) during evolution.",
            [_a("Merger", "", ())],
            tier=2,
        ),
        "optimistic_ce": _col(
            "uint8",
            "",
            "Flag that returns TRUE if a radiative-envelope donor survives the CE (requires --common-envelope-allow-radiative-envelope-survive TRUE).",
            [_a("Optimistic_CE", "", ())],
            tier=2,
        ),
        "rlof1": _col(
            "uint8",
            "",
            "Flag to indicate whether the star is currently undergoing Roche Lobe overflow.",
            [_a("RLOF(1)", "", ())],
            tier=2,
        ),
        "rlof2": _col(
            "uint8",
            "",
            "Flag to indicate whether the star is currently undergoing Roche Lobe overflow.",
            [_a("RLOF(2)", "", ())],
            tier=2,
        ),
        "radius1_before_ce": _col(
            "float64",
            "Rsun",
            "Radius of the primary star at the onset of RLOF leading to the common-envelope episode.",
            [_a("Radius(1)<CE", "Rsun", ())],
            tier=2,
        ),
        "radius1_after_ce": _col(
            "float64",
            "Rsun",
            "Radius of the primary star immediately following common envelope event.",
            [_a("Radius(1)>CE", "Rsun", ())],
            tier=2,
        ),
        "radius2_before_ce": _col(
            "float64",
            "Rsun",
            "Radius of the secondary star at the onset of RLOF leading to the common-envelope episode.",
            [_a("Radius(2)<CE", "Rsun", ())],
            tier=2,
        ),
        "radius2_after_ce": _col(
            "float64",
            "Rsun",
            "Radius of the secondary star immediately following common envelope event.",
            [_a("Radius(2)>CE", "Rsun", ())],
            tier=2,
        ),
        "record_type": _col(
            "uint32",
            "",
            "COMPAS record type of this row (which kind of record was written).",
            [_a("Record_Type", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "roche_lobe1_before_ce": _col(
            "float64",
            "Rsun",
            "Roche radius of the primary star at the onset of RLOF leading to the common-envelope episode.",
            [_a("RocheLobe(1)<CE", "Rsun", ())],
            tier=2,
        ),
        "roche_lobe1_after_ce": _col(
            "float64",
            "Rsun",
            "Roche radius of the primary star immediately following common envelope event.",
            [_a("RocheLobe(1)>CE", "Rsun", ())],
            tier=2,
        ),
        "roche_lobe2_before_ce": _col(
            "float64",
            "Rsun",
            "Roche radius of the secondary star at the onset of RLOF leading to the common-envelope episode.",
            [_a("RocheLobe(2)<CE", "Rsun", ())],
            tier=2,
        ),
        "roche_lobe2_after_ce": _col(
            "float64",
            "Rsun",
            "Roche radius of the secondary star immediately following common envelope event.",
            [_a("RocheLobe(2)>CE", "Rsun", ())],
            tier=2,
        ),
        "semi_major_axis_before_ce": _col(
            "float64",
            "AU",
            "Semi-major axis at the onset of RLOF leading to the common-envelope episode.",
            [_a("SemiMajorAxis<CE", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU.",
        ),
        "semi_major_axis_after_ce": _col(
            "float64",
            "AU",
            "Semi-major axis immediately following common envelope event.",
            [_a("SemiMajorAxis>CE", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU.",
        ),
        "semi_major_axis_stage1_after_ce": _col(
            "float64",
            "AU",
            "Semi-major axis immediately following stage 1 of a 2-stage common envelope event (zero for other common envelope prescriptions).",
            [_a("SemiMajorAxisStage1>CE", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU.",
        ),
        "simultaneous_rlof": _col(
            "uint8",
            "",
            "Flag to indicate that both stars are undergoing RLOF.",
            [_a("Simultaneous_RLOF", "", ())],
            tier=2,
        ),
        "stellar_type1_after_ce": _col(
            "int32", "", "Stellar type (per Hurley2000).", [_a("Stellar_Type(1)", "", ())], tier=2
        ),
        "stellar_type1_before_ce": _col(
            "int32",
            "",
            "Stellar type (per Hurley2000) of the primary star at the onset of RLOF leading to the common-envelope episode.",
            [_a("Stellar_Type(1)<CE", "", ())],
            tier=2,
        ),
        "stellar_type2_after_ce": _col(
            "int32", "", "Stellar type (per Hurley2000).", [_a("Stellar_Type(2)", "", ())], tier=2
        ),
        "stellar_type2_before_ce": _col(
            "int32",
            "",
            "Stellar type (per Hurley2000) of the secondary star at the onset of RLOF leading to the common-envelope episode.",
            [_a("Stellar_Type(2)<CE", "", ())],
            tier=2,
        ),
        "tau_circ": _col("float64", "Myr", "Tidal circularisation timescale", [_a("Tau_Circ", "Myr", ())], tier=2),
        "tau_dynamical1_before_ce": _col(
            "float64",
            "Myr",
            "Dynamical timescale immediately prior to common envelope event.",
            [_a("Tau_Dynamical<CE(1)", "Myr", ())],
            tier=2,
        ),
        "tau_dynamical2_before_ce": _col(
            "float64",
            "Myr",
            "Dynamical timescale immediately prior to common envelope event.",
            [_a("Tau_Dynamical<CE(2)", "Myr", ())],
            tier=2,
        ),
        "tau_radial1_before_ce": _col(
            "float64",
            "Myr",
            "e-folding time of stellar radius immediately following common envelope event.",
            [_a("Tau_Radial<CE(1)", "Myr", ())],
            tier=2,
        ),
        "tau_radial2_before_ce": _col(
            "float64",
            "Myr",
            "e-folding time of stellar radius immediately following common envelope event.",
            [_a("Tau_Radial<CE(2)", "Myr", ())],
            tier=2,
        ),
        "tau_sync1": _col(
            "float64",
            "Myr",
            "Tidal synchronisation timescale for the primary star.",
            [_a("Tau_Sync(1)", "Myr", ())],
            tier=2,
        ),
        "tau_sync2": _col(
            "float64",
            "Myr",
            "Tidal synchronisation timescale for the secondary star.",
            [_a("Tau_Sync(2)", "Myr", ())],
            tier=2,
        ),
        "tau_thermal1_before_ce": _col(
            "float64",
            "Myr",
            "Thermal timescale at the onset of the unstable RLOF leading to the CE.",
            [_a("Tau_Thermal<CE(1)", "Myr", ())],
            tier=2,
        ),
        "tau_thermal2_before_ce": _col(
            "float64",
            "Myr",
            "Thermal timescale at the onset of the unstable RLOF leading to the CE.",
            [_a("Tau_Thermal<CE(2)", "Myr", ())],
            tier=2,
        ),
        "teff1_before_ce": _col(
            "float64",
            "K",
            "Effective temperature at the unstable RLOF leading to the CE.",
            [_a("Teff<CE(1)", "K", ())],
            tier=2,
        ),
        "teff2_before_ce": _col(
            "float64",
            "K",
            "Effective temperature at the unstable RLOF leading to the CE.",
            [_a("Teff<CE(2)", "K", ())],
            tier=2,
        ),
        "time_ce": _col("float64", "Myr", "Time since ZAMS.", [_a("Time", "Myr", ())], tier=2),
        "zeta_lobe": _col(
            "float64",
            "",
            "The logarithmic derivative of Roche lobe radius with respect to donor mass for q=\\frac{Md}{Ma} at the onset of the RLOF.",
            [_a("Zeta_Lobe", "", ())],
            tier=2,
        ),
        "zeta_star": _col(
            "float64",
            "",
            "Mass-radius exponent of the star at the onset of the RLOF. Calculated differently based on the value of program option --zeta-prescription",
            [_a("Zeta_Star", "", ())],
            tier=2,
        ),
    },
    # ------------------------------------------------------------------------------------
    "supernovae": {
        "seed": _col("uint64", "", "Unique ID of the binary.", [_a("SEED", "", ())]),
        "applied_kick_magnitude_sn": _col(
            "float64",
            "km s^-1",
            "Magnitude of natal kick received during a supernova. Calculated using the drawn kick magnitude.",
            [_a("Applied_Kick_Magnitude(SN)", "km s^-1", ())],
            tier=2,
        ),
        "component_speed_cp": _col(
            "float64",
            "km s^-1",
            "Speed of the companion star (the star that did not explode) after the supernova.",
            [_a("ComponentSpeed(CP)", "km s^-1", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "component_speed_sn": _col(
            "float64",
            "km s^-1",
            "Speed of the star that exploded (now a compact object) after the supernova.",
            [_a("ComponentSpeed(SN)", "km s^-1", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "drawn_kick_magnitude_sn": _col(
            "float64",
            "km s^-1",
            "Magnitude of natal kick without accounting for fallback. Supplied by user in grid file or drawn from distribution (default). This value is used to calculate the actual kick magnitude.",
            [_a("Drawn_Kick_Magnitude(SN)", "km s^-1", ())],
            tier=2,
        ),
        "eccentricity_after_sn": _col("float64", "", "Orbital eccentricity.", [_a("Eccentricity", "", ())], tier=2),
        "eccentricity_before_sn": _col(
            "float64",
            "",
            "Eccentricity of the binary immediately prior to supernova event.",
            [_a("Eccentricity<SN", "", ())],
            tier=2,
        ),
        "experienced_rlof_sn": _col(
            "uint8",
            "",
            "Flag to indicate whether the star has overflowed its Roche Lobe at any time prior to the current timestep.",
            [_a("Experienced_RLOF(SN)", "", ())],
            tier=2,
        ),
        "fallback_fraction_sn": _col(
            "float64", "", "Fallback fraction during a supernova.", [_a("Fallback_Fraction(SN)", "", ())], tier=2
        ),
        "is_hydrogen_poor_sn": _col(
            "uint8", "", "Flag to indicate if the star is hydrogen poor.", [_a("Is_Hydrogen_Poor(SN)", "", ())], tier=2
        ),
        "mt_donor_history_sn": _col(
            "str",
            "",
            "A list of all of the stellar types from which the current star was a Mass Transfer donor. This can be readily converted into the different cases of Mass Transfer, depending on the working definition. The output string is formatted as #-#-#... where each # represents a stellar type, in chronological order. E.g, 2-8 means the star was an MT donor as a HG (stellar type 2) star, and later as a HeHG (stellar type 8) star.",
            [_a("MT_Donor_Hist(SN)", "", ())],
            tier=2,
        ),
        "mass_cp": _col("float64", "Msun", "Mass.", [_a("Mass(CP)", "Msun", ())], tier=2),
        "mass_sn": _col("float64", "Msun", "Mass.", [_a("Mass(SN)", "Msun", ())], tier=2),
        "co_core_mass_at_cc_sn": _col(
            "float64",
            "Msun",
            "Carbon-Oxygen core mass immediately prior to a supernova.",
            [_a("Mass_CO_Core@CO(SN)", "Msun", ())],
            tier=2,
        ),
        "core_mass_at_cc_sn": _col(
            "float64",
            "Msun",
            "Core mass immediately prior to a supernova.",
            [_a("Mass_Core@CO(SN)", "Msun", ())],
            tier=2,
        ),
        "he_core_mass_at_cc_sn": _col(
            "float64",
            "Msun",
            "Helium core mass immediately prior to a supernova.",
            [_a("Mass_He_Core@CO(SN)", "Msun", ())],
            tier=2,
        ),
        "total_mass_at_cc_sn": _col(
            "float64",
            "Msun",
            "Total mass of the star at the beginning of a supernova event.",
            [_a("Mass_Total@CO(SN)", "Msun", ())],
            tier=2,
        ),
        "orb_velocity_before_sn": _col(
            "float64",
            "km s^-1",
            "Orbital velocity of the binary just before the supernova.",
            [_a("Orb_Velocity<SN", "km s^-1", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "orbital_am_vector_x_after_sn": _col(
            "float64",
            "",
            "x-component of the normalized orbital AM unit vector, calculated after a SN in the birth reference frame (with z parallel to birth orbital AM, and x parallel to the LRL vector)",
            [_a("Orbital_AM_Vector>SN_X", "", ())],
            tier=2,
        ),
        "orbital_am_vector_y_after_sn": _col(
            "float64",
            "",
            "y-component of the normalized orbital AM unit vector, calculated after a SN in the birth reference frame (with z parallel to birth orbital AM, and x parallel to the LRL vector)",
            [_a("Orbital_AM_Vector>SN_Y", "", ())],
            tier=2,
        ),
        "orbital_am_vector_z_after_sn": _col(
            "float64",
            "",
            "z-component of the normalized orbital AM unit vector, calculated after a SN in the birth reference frame (with z parallel to birth orbital AM, and x parallel to the LRL vector)",
            [_a("Orbital_AM_Vector>SN_Z", "", ())],
            tier=2,
        ),
        "core_radius_at_cc_sn": _col(
            "float64",
            "Rsun",
            "Core radius immediately prior to a supernova.",
            [_a("Radius_Core@CO(SN)", "Rsun", ())],
            tier=2,
        ),
        "total_radius_at_cc_sn": _col(
            "float64",
            "Rsun",
            "Total radius of the star at the beginning of a supernova event.",
            [_a("Radius_Total@CO(SN)", "Rsun", ())],
            tier=2,
        ),
        "record_type": _col(
            "uint32",
            "",
            "COMPAS record type of this row (which kind of record was written).",
            [_a("Record_Type", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "sn_kick_mean_anomaly_sn": _col(
            "float64",
            "",
            "Mean anomaly of supernova kick. Supplied by user in grid file, default = random number drawn from [0..2\u03c0).",
            [_a("SN_Kick_Mean_Anomaly(SN)", "", ())],
            tier=2,
        ),
        "sn_kick_phi_sn": _col(
            "float64",
            "",
            "Angle between 'x' and 'y', both in the orbital plane of supernovae vector (rad). Supplied by user in grid file, default = random number drawn from [0..2\u03c0).",
            [_a("SN_Kick_Phi(SN)", "", ())],
            tier=2,
        ),
        "sn_kick_theta_sn": _col(
            "float64",
            "",
            "Angle between the orbital plane and the \u2019z\u2019 axis of supernovae vector (rad). Supplied by user in grid file, default = drawn from distribution specified by program option --kick direction.",
            [_a("SN_Kick_Theta(SN)", "", ())],
            tier=2,
        ),
        "sn_orbit_inclination_angle": _col(
            "float64",
            "",
            "Angle between the orbital planes before and after the supernova.",
            [_a("SN_Orbit_Inclination_Angle", "", ())],
            tier=2,
            notes="Not in the COMPAS documentation; description written by GROWL.",
        ),
        "sn_type_sn": _col(
            "int32",
            "",
            "The type of supernova event currently being experienced by the star. Printed as one of.. list-table:: :widths: 20 10 :header-rows: 0 :class: aligned-text",
            [_a("SN_Type(SN)", "", ())],
            tier=2,
        ),
        "semi_major_axis_after_sn": _col(
            "float64",
            "AU",
            "Semi-major axis.",
            [_a("SemiMajorAxis", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU. COMPAS can write this column in AU or Rsun (check the units attribute).",
        ),
        "semi_major_axis_before_sn": _col(
            "float64",
            "AU",
            "Semi-major axis immediately prior to supernova event.",
            [_a("SemiMajorAxis<SN", "Rsun", ())],
            tier=2,
            notes="COMPAS writes this column in Rsun; GROWL stores it in AU. COMPAS can write this column in AU or Rsun (check the units attribute).",
        ),
        "stellar_type_cp": _col(
            "int32", "", "Stellar type (per Hurley2000).", [_a("Stellar_Type(CP)", "", ())], tier=2
        ),
        "stellar_type_sn": _col(
            "int32", "", "Stellar type (per Hurley2000).", [_a("Stellar_Type(SN)", "", ())], tier=2
        ),
        "stellar_type_prev_sn": _col(
            "int32",
            "",
            "Stellar type (per Hurley2000) at previous timestep.",
            [_a("Stellar_Type_Prev(SN)", "", ())],
            tier=2,
        ),
        "supernova_state": _col(
            "int32",
            "",
            "Indicates which star(s) went supernova. Will be printed as one of:.. list-table:: :widths: 45 5 :header-rows: 0 :class: aligned-text",
            [_a("Supernova_State", "", ())],
            tier=2,
        ),
        "systemic_speed": _col(
            "float64",
            "km s^-1",
            "Post-supernova systemic (centre-of-mass) speed.",
            [_a("SystemicSpeed", "km s^-1", ())],
            tier=2,
        ),
        "systemic_velocity_x": _col(
            "float64",
            "km s^-1",
            "Post-supernova systemic (centre-of-mass) velocity in x-direction.",
            [_a("SystemicVelocityX", "km s^-1", ())],
            tier=2,
        ),
        "systemic_velocity_y": _col(
            "float64",
            "km s^-1",
            "Post-supernova systemic (centre-of-mass) velocity in y-direction.",
            [_a("SystemicVelocityY", "km s^-1", ())],
            tier=2,
        ),
        "systemic_velocity_z": _col(
            "float64",
            "km s^-1",
            "Post-supernova systemic (centre-of-mass) velocity in z-direction.",
            [_a("SystemicVelocityZ", "km s^-1", ())],
            tier=2,
        ),
        "time_sn": _col("float64", "Myr", "Time since ZAMS.", [_a("Time", "Myr", ())], tier=2),
        "unbound": _col(
            "uint8",
            "",
            "Flag to indicate the binary is unbound (or has become unbound after a supernova event).",
            [_a("Unbound", "", ())],
            tier=2,
        ),
    },
    "rates": {
        "dco_mask": _col(
            "bool",
            "",
            "One entry per row of `double_compact_objects`: True if that double compact object "
            "is included in the rates below.",
            [_a("DCOmask", "")],
            notes="The rows of merger_rate follow the True entries of dco_mask, in order.",
        ),
        "redshift_bin_edges": _col(
            "float64",
            "",
            "Edges of the redshift bins of merger_rate (one more entry than merger_rate has columns).",
            [_a("redshifts", "")],
            expected_range=(0, 100),
        ),
        "merger_rate": _col(
            "float64",
            "Gpc^-3 yr^-1",
            "Merger rate density contributed by each double compact object (rows), averaged "
            "over each redshift bin (columns).",
            [_a("merger_rate", "Gpc^-3 yr^-1")],
            expected_range=(0, None),
        ),
        "merger_rate_z0": _col(
            "float64",
            "Gpc^-3 yr^-1",
            "Merger rate density contributed by each double compact object today (z = 0).",
            [_a("merger_rate_z0", "Gpc^-3 yr^-1")],
            expected_range=(0, None),
        ),
    },
}

# Columns added to every double-compact-object table that is prepared for cosmic integration
# with SSPC (Task 8; growl_tools.standard_format.write_growl_file). They are not expected in the
# data files themselves: SSPC needs each of its inputs as one column, and these are computed.
DERIVED_COLUMNS = {
    "formation_efficiency_per_solar_mass": _col(
        "float64",
        "Msun^-1",
        "eta_i = w_i / (N_j * M_rep): how many systems like this one form per solar mass of star "
        "formation in this system's metallicity bin j. The metallicity bin edges are stored in "
        "the file (growl/metallicity_bin_edges) and a cosmic integration must use the same edges.",
        notes="Depends on the metallicity bins and on the sampling setup stored in the file's growl metadata.",
    ),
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
        return "; ".join(
            f"`{a['name']}`"
            + (f" ({a['unit']})" if a["unit"] else "")
            + (f" in {', '.join(a['seen_in'])}" if a["seen_in"] else "")
            for a in c["aliases"]
        )

    for group, cols in STANDARD_COLUMNS.items():
        g = STANDARD_GROUPS[group]
        out += [
            f"## `{group}`",
            "",
            f"One row = {g['row']}.",
            "",
            "Names in data files: " + ", ".join(f"`{a}`" for a in g["aliases"]) + ".",
            "",
        ]
        if g["notes"]:
            out += [g["notes"], ""]
        out += [
            "| Column | Unit | Tier | Description | Names in data files | Notes | Status |",
            "|---|---|---|---|---|---|---|",
        ]
        for name, c in cols.items():
            cells = [
                f"`{name}`",
                c["unit"] or "-",
                str(c["tier"]),
                c["description"],
                aliases_md(c),
                c["notes"],
                c["status"],
            ]
            out.append("| " + " | ".join(s.replace("|", "\\|") for s in cells) + " |")
        out.append("")
    out += [
        "## Columns added for cosmic integration (Task 8)",
        "",
        "This column is not expected in the data files. It is computed and added to every "
        "double-compact-object table that is prepared for cosmic integration with SSPC "
        "(`input_data/<name>`, see below):",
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
        "(`normalized_yield`), `delay_time` (Myr) and `metallicity_zams`, and use "
        "`growl/metallicity_bin_edges` as the metallicity bin edges of the star formation "
        "history.",
    ]
    return "\n".join(out)


if __name__ == "__main__":
    print(standard_columns_markdown())
