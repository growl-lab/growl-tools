# GROWL standard columns

Version **0.2-draft**. This page is generated from `src/growl_tools/standard_columns.py`; edit that file, then run `python -m growl_tools.standard_columns > docs/standard_columns.md`.

The standard names are code-neutral. `1` and `2` are star labels (star 1 is the initially more massive star), `_zams` marks values at birth and `_dco` values at the formation of the double compact object. The names used in data files are listed as other names, with their unit and the datasets they were found in.

Tier-1 columns come from the reference dataset, van Son et al. (2022a, 2023) fiducial COMPAS model (onboarding tutorial file), `COMPAS_Output_wWeights.h5`, [doi:10.5281/zenodo.7612755](https://doi.org/10.5281/zenodo.7612755), plus the initial semi-major axis. Status `to_check` means drafted but not yet reviewed by a GROWL mentor.

## `systems`

One row = one simulated binary (every binary that was evolved, whatever its outcome).

Names in data files: `BSE_System_Parameters`, `SystemParameters`.

Needed to know how many binaries were simulated, and so for the formation efficiency. 'SystemParameters' is the older COMPAS name (seen in vanson-2022-weightymatter).

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary (the random seed it was evolved with). Links rows between groups. | `SEED` in vanson-2023-sfrd |  | to_check |
| `mass1_zams` | Msun | 1 | Birth (zero-age main sequence, ZAMS) mass of star 1, the initially more massive star. | `Mass@ZAMS(1)` (Msun) in vanson-2023-sfrd; `M1ZAMS` (Msun) in broekgaarden-2022-dcorates |  | to_check |
| `mass2_zams` | Msun | 1 | Birth (ZAMS) mass of star 2, the initially less massive star. | `Mass@ZAMS(2)` (Msun) in vanson-2023-sfrd; `M2ZAMS` (Msun) in broekgaarden-2022-dcorates |  | to_check |
| `metallicity_zams` | - | 1 | Birth metallicity Z: the mass fraction of elements heavier than helium. Both stars have the same Z. | `Metallicity@ZAMS(1)` in vanson-2023-sfrd; `Metallicity1` in broekgaarden-2022-dcorates | Solar is Z ~ 0.0142 (Asplund+2009) in recent COMPAS versions; older papers use 0.02. Check which one your paper uses. | to_check |
| `semi_major_axis_zams` | AU | 1 | Initial semi-major axis of the orbit. | `SemiMajorAxis@ZAMS` (AU); `separationInitial` (AU) in broekgaarden-2022-dcorates | Not in the tutorial file; added as tier 1 because it sets the initial conditions. Some codes store the orbital period instead. | to_check |
| `eccentricity_zams` | - | 1 | Initial eccentricity of the orbit. | `Eccentricity@ZAMS` |  | to_check |
| `weight` | - | 2 | Statistical weight of the binary from adaptive importance sampling, stored per simulated binary. | `mixture_weight`; `weight` in broekgaarden-2022-dcorates | Some files store the sampling weight per simulated binary instead of (or as well as) in the double-compact-object table. | to_check |
| `stellar_type1_zams` | - | 1 | Stellar type of star 1 at birth, as a Hurley et al. (2000) code (1 = main-sequence star; 16 = chemically homogeneous star in COMPAS). | `Stellar_Type@ZAMS(1)` in vanson-2023-sfrd |  | to_check |
| `stellar_type2_zams` | - | 1 | Stellar type of star 2 at birth (Hurley et al. 2000 code). | `Stellar_Type@ZAMS(2)` in vanson-2023-sfrd |  | to_check |
| `che_on_ms1` | - | 2 | Flag to indicate whether the star evolved as a CH star for its entire MS lifetime. | `CH_on_MS(1)` |  | to_check |
| `che_on_ms2` | - | 2 | Flag to indicate whether the star evolved as a CH star for its entire MS lifetime. | `CH_on_MS(2)` |  | to_check |
| `equilibrated_at_birth` | - | 2 | Flag to indicate whether stars had masses equilibrated and orbit circularised at birth due to Roche lobe overflow. | `Equilibrated_At_Birth` |  | to_check |
| `error` | - | 2 | Error number (if error condition exists, else 0). Refer to the COMPAS documentation for possible values. | `Error` |  | to_check |
| `evolution_status` | - | 2 | Final evolution status. Refer to the COMPAS documentation for possible values. | `Evolution_Status` |  | to_check |
| `merger` | - | 2 | Flag to indicate the stars merged (were touching) during evolution. | `Merger` |  | to_check |
| `merger_at_birth` | - | 2 | Flag to indicate the stars merged (were touching) at birth. | `Merger_At_Birth` |  | to_check |
| `metallicity2_zams` | - | 2 | ZAMS Metallicity. | `Metallicity@ZAMS(2)` |  | to_check |
| `omega1_zams` | Hz | 2 | Angular frequency at ZAMS. | `Omega@ZAMS(1)` (Hz) |  | to_check |
| `omega2_zams` | Hz | 2 | Angular frequency at ZAMS. | `Omega@ZAMS(2)` (Hz) |  | to_check |
| `po_ce_alpha` | - | 2 | Value of program option --common-envelope-alpha | `PO_CE_Alpha` |  | to_check |
| `po_ce_formalism` | - | 2 | Value of the program option --common-envelope-formalism, as an integer code. | `PO_CE_Formalism` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `po_lbv_factor` | - | 2 | Value of program option --luminous-blue-variable-multiplier | `PO_LBV_Factor` |  | to_check |
| `po_sigma_kick_ccsn_bh` | km s^-1 | 2 | Value of program option --kick-magnitude-sigma-CCSN-BH | `PO_Sigma_Kick_CCSN_BH` (km s^-1) |  | to_check |
| `po_sigma_kick_ccsn_ns` | km s^-1 | 2 | Value of program option --kick-magnitude-sigma-CCSN-NS | `PO_Sigma_Kick_CCSN_NS` (km s^-1) |  | to_check |
| `po_sigma_kick_ecsn` | km s^-1 | 2 | Value of program option --kick-magnitude-sigma-ECSN | `PO_Sigma_Kick_ECSN` (km s^-1) |  | to_check |
| `po_sigma_kick_ussn` | km s^-1 | 2 | Value of program option --kick-magnitude-sigma-USSN | `PO_Sigma_Kick_USSN` (km s^-1) |  | to_check |
| `po_wr_factor` | - | 2 | Value of program option --wolf-rayet-multiplier | `PO_WR_Factor` |  | to_check |
| `record_type` | - | 2 | COMPAS record type of this row (which kind of record was written). | `Record_Type` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `sn_kick_magnitude_random_number1` | - | 2 | Random number for drawing the supernova kick magnitude (if required). Supplied by user in grid file, default = random number drawn from [0..1). | `SN_Kick_Magnitude_Random_Number(1)` |  | to_check |
| `sn_kick_magnitude_random_number2` | - | 2 | Random number for drawing the supernova kick magnitude (if required). Supplied by user in grid file, default = random number drawn from [0..1). | `SN_Kick_Magnitude_Random_Number(2)` |  | to_check |
| `stellar_type1_final` | - | 2 | Stellar type (per Hurley2000). | `Stellar_Type(1)` |  | to_check |
| `stellar_type2_final` | - | 2 | Stellar type (per Hurley2000). | `Stellar_Type(2)` |  | to_check |
| `unbound` | - | 2 | Flag to indicate the binary is unbound (or has become unbound after a supernova event). | `Unbound` |  | to_check |

## `double_compact_objects`

One row = one binary that formed a double compact object (BH+BH, BH+NS or NS+NS).

Names in data files: `BSE_Double_Compact_Objects`, `DoubleCompactObjects`, `doubleCompactObjects`.

'DoubleCompactObjects' is the older COMPAS name (seen in vanson-2022-weightymatter); 'doubleCompactObjects' is the legacy COMPAS name.

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary; the same as in `systems`. | `SEED` in vanson-2023-sfrd |  | to_check |
| `mass1_dco` | Msun | 1 | Mass of the compact object (black hole or neutron star) that star 1 became. | `Mass(1)` (Msun) in vanson-2023-sfrd; `M1` (Msun) in broekgaarden-2022-dcorates | Star 1 is the initially more massive star, NOT necessarily the heavier compact object. Use max(mass1_dco, mass2_dco) for the primary mass m1. | to_check |
| `mass2_dco` | Msun | 1 | Mass of the compact object that star 2 became. | `Mass(2)` (Msun) in vanson-2023-sfrd; `M2` (Msun) in broekgaarden-2022-dcorates |  | to_check |
| `stellar_type1_dco` | - | 1 | Final stellar type of star 1 (Hurley et al. 2000 code): 13 = neutron star, 14 = black hole. | `Stellar_Type(1)` in vanson-2023-sfrd; `stellarType1` in broekgaarden-2022-dcorates |  | to_check |
| `stellar_type2_dco` | - | 1 | Final stellar type of star 2 (13 = neutron star, 14 = black hole). | `Stellar_Type(2)` in vanson-2023-sfrd; `stellarType2` in broekgaarden-2022-dcorates |  | to_check |
| `metallicity_zams` | - | 1 | Birth metallicity Z of the binary (copied here so the table can be used on its own). | `Metallicity@ZAMS(1)` in vanson-2023-sfrd; `Metallicity1` in broekgaarden-2022-dcorates | Most files store the metallicity only in `systems`; growl-standardize then copies it here, matching rows on `seed`. | to_check |
| `dco_formation_time` | Myr | 1 | Time from the birth of the binary to the formation of the double compact object (the second supernova). | `Time` (Myr) in vanson-2023-sfrd; `tform` (Myr) in broekgaarden-2022-dcorates |  | to_check |
| `coalescence_time` | Myr | 1 | Time from the formation of the double compact object to its merger by gravitational-wave emission. The delay time is dco_formation_time + coalescence_time. | `Coalescence_Time` (Myr) in vanson-2023-sfrd; `tc` (Myr) in broekgaarden-2022-dcorates | Computed with Peters (1964); non-merging systems can have very large values. | to_check |
| `delay_time` | Myr | 1 | Time from the birth of the binary to the merger of the double compact object: dco_formation_time + coalescence_time. |  | COMPAS does not store it; growl-standardize computes it as dco_formation_time + coalescence_time when a file does not have it. | to_check |
| `semi_major_axis_dco` | AU | 1 | Semi-major axis of the orbit when the double compact object forms. | `SemiMajorAxis@DCO` (AU); `separationDCOFormation` (AU) in broekgaarden-2022-dcorates |  | to_check |
| `eccentricity_dco` | - | 1 | Eccentricity of the orbit when the double compact object forms. | `Eccentricity@DCO` |  | to_check |
| `merges_hubble_time` | - | 1 | 1 if the double compact object merges within the age of the Universe (a Hubble time), else 0. | `Merges_Hubble_Time` in vanson-2023-sfrd; `mergesInHubbleTimeFlag` in broekgaarden-2022-dcorates | Check whether the code compares the coalescence time or the full delay time with the Hubble time. | to_check |
| `n_common_envelopes` | - | 1 | Number of common-envelope events the binary went through. 0 means only stable mass transfer (or none). | `CE_Event_Counter` in vanson-2023-sfrd |  | to_check |
| `optimistic_ce` | - | 1 | 1 if the binary survived a common envelope with a Hertzsprung-gap donor. Kept in the 'optimistic' CE assumption, removed in the 'pessimistic' one. | `Optimistic_CE` in vanson-2023-sfrd; `optimisticCEFlag` in broekgaarden-2022-dcorates |  | to_check |
| `immediate_rlof_after_ce` | - | 1 | 1 if a star filled its Roche lobe straight after a common envelope. These systems are usually treated as mergers and removed. | `Immediate_RLOF>CE` in vanson-2023-sfrd |  | to_check |
| `mt_donor_history1` | - | 2 | Stellar types of star 1 each time it was a mass-transfer donor, as a string of Hurley type codes (e.g. '2-4'). | `MT_Donor_Hist(1)` in vanson-2023-sfrd | Not in default COMPAS output (added for the van Son et al. files). Stored as a byte string. | to_check |
| `mt_donor_history2` | - | 2 | The same as mt_donor_history1, for star 2. | `MT_Donor_Hist(2)` in vanson-2023-sfrd |  | to_check |
| `weight` | - | 1 | Statistical weight of the binary from adaptive importance sampling (e.g. STROOPWAFEL). Sum weights instead of counting rows. | `mixture_weight` in vanson-2023-sfrd; `weight` in broekgaarden-2022-dcorates | Not standard COMPAS output: added by the sampling code. A fairly sampled dataset has no weight column (every weight is 1). If the weight is only in `systems`, growl-standardize copies it here, matching rows on `seed`. | to_check |
| `record_type` | - | 2 | COMPAS record type of this row (which kind of record was written). | `Record_Type` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `recycled_ns1` | - | 2 | Flag to indicate whether the object was a recycled neutron star at any time prior to the current timestep (was a neutron star accreting mass). | `Recycled_NS(1)` |  | to_check |
| `recycled_ns2` | - | 2 | Flag to indicate whether the object was a recycled neutron star at any time prior to the current timestep (was a neutron star accreting mass). | `Recycled_NS(2)` |  | to_check |

## `mass_transfer`

One row = one time step during mass transfer (Roche-lobe overflow); a binary can have thousands of rows.

Names in data files: `BSE_RLOF`.

Optional: many published files do not include it. Default COMPAS output writes one row per time step of mass transfer, not one per mass-transfer episode (see mt_episode_number). Has no weight column: take the weight from the binary's seed.

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary. | `SEED` in vanson-2023-sfrd |  | to_check |
| `mt_event_number` | - | 1 | Running number of this row within the binary, starting at 1 (the COMPAS counter). It counts rows, which can be time steps (e.g. COMPAS v03.29.02 default output) or mass-transfer episodes, depending on the version and settings. | `MT_Event_Counter` in vanson-2023-sfrd | The COMPAS documentation describes it as the number of Roche-lobe overflow episodes, but in the files we checked it always equals the row number. Use mt_episode_number for episodes. | to_check |
| `mt_episode_number` | - | 2 | Number of the mass-transfer episode this row belongs to, starting at 1 for each binary. A new episode starts when the stellar type of either star or the donor changes; a short pause in mass transfer does not start a new episode (see growl_tools.derive.mt_episode_numbers). |  | Not stored by COMPAS: computed by growl-standardize when the file has the stellar types and RLOF flags of each row. | to_check |
| `time_before_mt` | Myr | 2 | Time since ZAMS at the start of this row. | `Time<MT` (Myr) |  | to_check |
| `time_after_mt` | Myr | 2 | Time since ZAMS at the end of this row. | `Time>MT` (Myr) |  | to_check |
| `stellar_type1_before_mt` | - | 2 | Stellar type of star 1 at the start of this row. | `Stellar_Type(1)<MT` |  | to_check |
| `stellar_type2_before_mt` | - | 2 | Stellar type of star 2 at the start of this row. | `Stellar_Type(2)<MT` |  | to_check |
| `stellar_type1_after_mt` | - | 2 | Stellar type of star 1 at the end of this row. | `Stellar_Type(1)>MT` |  | to_check |
| `stellar_type2_after_mt` | - | 2 | Stellar type of star 2 at the end of this row. | `Stellar_Type(2)>MT` |  | to_check |
| `rlof1_before_mt` | - | 2 | 1 if star 1 overflows its Roche lobe at the start of this row. | `RLOF(1)<MT` |  | to_check |
| `rlof2_before_mt` | - | 2 | 1 if star 2 overflows its Roche lobe at the start of this row. | `RLOF(2)<MT` |  | to_check |
| `ce_after_mt` | - | 1 | 1 if this mass-transfer event ended in a common envelope (it was unstable). | `CEE>MT` in vanson-2023-sfrd |  | to_check |
| `rlof1_after_mt` | - | 1 | 1 if star 1 still overflows its Roche lobe after this event. | `RLOF(1)>MT` in vanson-2023-sfrd |  | to_check |
| `rlof2_after_mt` | - | 1 | 1 if star 2 still overflows its Roche lobe after this event. | `RLOF(2)>MT` in vanson-2023-sfrd |  | to_check |
| `mass1_before_mt` | Msun | 1 | Mass of star 1 just before this event. | `Mass(1)<MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass1_after_mt` | Msun | 1 | Mass of star 1 just after this event. | `Mass(1)>MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass2_before_mt` | Msun | 1 | Mass of star 2 just before this event. | `Mass(2)<MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass2_after_mt` | Msun | 1 | Mass of star 2 just after this event. | `Mass(2)>MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `eccentricity_before_mt` | - | 1 | Orbital eccentricity just before this event. | `Eccentricity<MT` in vanson-2023-sfrd |  | to_check |
| `eccentricity_after_mt` | - | 1 | Orbital eccentricity just after this event. | `Eccentricity>MT` in vanson-2023-sfrd | Values above 1, together with a negative semi-major axis, mean that the orbit is unbound: the binary was disrupted, e.g. by a supernova in the same time step as a common envelope. | to_check |
| `mass_transfer_efficiency_beta` | - | 2 | Mass transfer efficiency: the fraction of the mass lost by the donor that is accreted by the companion. | `Beta` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `mass_transfer_rate_donor` | Msun Myr^-1 | 2 | The rate at which mass is lost from the donor (M_\odot/yr) | `MassTransferRateDonor` (Msun Myr^-1) |  | to_check |
| `mass_transfer_timescale` | - | 2 | Timescale on which the mass transfer proceeds, as an integer code (e.g. nuclear, thermal, dynamical). | `MassTransferTimescale` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `merger` | - | 2 | Flag to indicate the stars merged (were touching) during evolution. | `Merger` |  | to_check |
| `radius1_before_mt` | Rsun | 2 | Radius of the primary at the onset of RLOF. | `Radius(1)<MT` (Rsun) |  | to_check |
| `radius1_after_mt` | Rsun | 2 | Radius of the primary immediately after RLOF. | `Radius(1)>MT` (Rsun) |  | to_check |
| `radius1_rl_ratio_step_start` | - | 2 | Ratio of star 1 radius to its RL, at the beginning of the timestep. | `Radius(1)\|RL<step` |  | to_check |
| `radius1_rl_ratio_step_end` | - | 2 | Ratio of star 1 radius to its RL, at the end of the timestep. | `Radius(1)\|RL>step` |  | to_check |
| `radius2_before_mt` | Rsun | 2 | Radius of the secondary at the onset of RLOF. | `Radius(2)<MT` (Rsun) |  | to_check |
| `radius2_after_mt` | Rsun | 2 | Radius of the secondary immediately after RLOF. | `Radius(2)>MT` (Rsun) |  | to_check |
| `radius2_rl_ratio_step_start` | - | 2 | Ratio of star 2 radius to its RL, at the beginning of the timestep. | `Radius(2)\|RL<step` |  | to_check |
| `radius2_rl_ratio_step_end` | - | 2 | Ratio of star 2 radius to its RL, at the end of the timestep. | `Radius(2)\|RL>step` |  | to_check |
| `record_type` | - | 2 | COMPAS record type of this row (which kind of record was written). | `Record_Type` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `semi_major_axis_before_mt` | AU | 2 | Semi-major Axis at the onset of RLOF. | `SemiMajorAxis<MT` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. | to_check |
| `semi_major_axis_after_mt` | AU | 2 | Semi-major Axis immediately after RLOF. | `SemiMajorAxis>MT` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. | to_check |
| `zeta_hurley1` | - | 2 | Adiabatic exponent calculated per Hurley2000 using core mass. | `Zeta_Hurley(1)` |  | to_check |
| `zeta_hurley2` | - | 2 | Adiabatic exponent calculated per Hurley2000 using core mass. | `Zeta_Hurley(2)` |  | to_check |
| `zeta_hurley_he1` | - | 2 | Adiabatic exponent calculated per Hurley2000 using He core mass. | `Zeta_Hurley_He(1)` |  | to_check |
| `zeta_hurley_he2` | - | 2 | Adiabatic exponent calculated per Hurley2000 using He core mass. | `Zeta_Hurley_He(2)` |  | to_check |
| `zeta_soberman1` | - | 2 | Adiabatic exponent calculated per Soberman1997 using core mass. | `Zeta_Soberman(1)` |  | to_check |
| `zeta_soberman2` | - | 2 | Adiabatic exponent calculated per Soberman1997 using core mass. | `Zeta_Soberman(2)` |  | to_check |
| `zeta_soberman_he1` | - | 2 | Adiabatic exponent calculated per Soberman1997 using He core mass. | `Zeta_Soberman_He(1)` |  | to_check |
| `zeta_soberman_he2` | - | 2 | Adiabatic exponent calculated per Soberman1997 using He core mass. | `Zeta_Soberman_He(2)` |  | to_check |

## `common_envelopes`

One row = one common-envelope event; a binary can have several rows.

Names in data files: `BSE_Common_Envelopes`, `CommonEnvelopes`.

Optional: many published files do not include it. growl-standardize uses it to compute n_common_envelopes, optimistic_ce and immediate_rlof_after_ce for each double compact object. 'CommonEnvelopes' is an older COMPAS name (seen in riley-2021-che).

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary. | `SEED` |  | to_check |
| `be_fixed1` | erg | 2 | Absolute value of the envelope binding energy calculated using a fixed lambda parameter. | `BE_Fixed(1)` (erg) |  | to_check |
| `be_fixed2` | erg | 2 | Absolute value of the envelope binding energy calculated using a fixed lambda parameter. | `BE_Fixed(2)` (erg) |  | to_check |
| `be_kruckow1` | erg | 2 | Absolute value of the envelope binding energy calculated using the fit by Vigna-Gomez2018 to Kruckow2016. Calculated using alpha = OPTIONS→CommonEnvelopeSlopeKruckow(). | `BE_Kruckow(1)` (erg) |  | to_check |
| `be_kruckow2` | erg | 2 | Absolute value of the envelope binding energy calculated using the fit by Vigna-Gomez2018 to Kruckow2016. Calculated using alpha = OPTIONS→CommonEnvelopeSlopeKruckow(). | `BE_Kruckow(2)` (erg) |  | to_check |
| `be_loveridge1` | erg | 2 | Absolute value of the envelope binding energy calculated as per Loveridge2011. | `BE_Loveridge(1)` (erg) |  | to_check |
| `be_loveridge2` | erg | 2 | Absolute value of the envelope binding energy calculated as per Loveridge2011. | `BE_Loveridge(2)` (erg) |  | to_check |
| `be_loveridge_winds1` | erg | 2 | Absolute value of the envelope binding energy calculated as per Webbink1984 & Loveridge2011 including winds. | `BE_Loveridge_Winds(1)` (erg) |  | to_check |
| `be_loveridge_winds2` | erg | 2 | Absolute value of the envelope binding energy calculated as per Webbink1984 & Loveridge2011 including winds. | `BE_Loveridge_Winds(2)` (erg) |  | to_check |
| `be_nanjing1` | erg | 2 | Absolute value of the envelope binding energy calculated as per the COMPAS documentation. | `BE_Nanjing(1)` (erg) |  | to_check |
| `be_nanjing2` | erg | 2 | Absolute value of the envelope binding energy calculated as per the COMPAS documentation. | `BE_Nanjing(2)` (erg) |  | to_check |
| `binding_energy1_before_ce` | erg | 2 | Absolute value of the binding energy at the onset of unstable RLOF leading to the CE. | `Binding_Energy<CE(1)` (erg) |  | to_check |
| `binding_energy2_before_ce` | erg | 2 | Absolute value of the binding energy at the onset of unstable RLOF leading to the CE. | `Binding_Energy<CE(2)` (erg) |  | to_check |
| `ce_event_number` | - | 2 | The number of common envelope events. | `CE_Event_Counter` |  | to_check |
| `double_core_ce` | - | 2 | Flag to indicate double-core common envelope. | `Double_Core_CE` |  | to_check |
| `eccentricity_before_ce` | - | 2 | Eccentricity at the onset of RLOF leading to the CE. | `Eccentricity<CE` |  | to_check |
| `eccentricity_after_ce` | - | 2 | Eccentricity immediately following common envelope event. | `Eccentricity>CE` |  | to_check |
| `immediate_rlof_after_ce` | - | 2 | Flag to indicate if either star overflows its Roche lobe immediately following common envelope event. | `Immediate_RLOF>CE` |  | to_check |
| `lambda1_at_ce` | - | 2 | Common-envelope lambda parameter calculated at the unstable RLOF leading to the CE. | `Lambda@CE(1)` |  | to_check |
| `lambda2_at_ce` | - | 2 | Common-envelope lambda parameter calculated at the unstable RLOF leading to the CE. | `Lambda@CE(2)` |  | to_check |
| `lambda_convective1` | - | 2 | Common-envelope lambda parameter of star 1, computed from the mass of its convective envelope. | `Lambda_Convective(1)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_convective2` | - | 2 | Common-envelope lambda parameter of star 2, computed from the mass of its convective envelope. | `Lambda_Convective(2)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_fixed1` | - | 2 | Universal common envelope lambda parameter specified by the user (program option --common-envelope-lambda). | `Lambda_Fixed(1)` |  | to_check |
| `lambda_fixed2` | - | 2 | Universal common envelope lambda parameter specified by the user (program option --common-envelope-lambda). | `Lambda_Fixed(2)` |  | to_check |
| `lambda_kruckow1` | - | 2 | Common-envelope lambda parameter of star 1, computed with the Kruckow et al. (2016) fit. | `Lambda_Kruckow(1)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_kruckow2` | - | 2 | Common-envelope lambda parameter of star 2, computed with the Kruckow et al. (2016) fit. | `Lambda_Kruckow(2)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_loveridge1` | - | 2 | Common-envelope lambda parameter of star 1, computed with the Loveridge et al. (2011) fit. | `Lambda_Loveridge(1)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_loveridge2` | - | 2 | Common-envelope lambda parameter of star 2, computed with the Loveridge et al. (2011) fit. | `Lambda_Loveridge(2)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_loveridge_winds1` | - | 2 | Common-envelope lambda parameter of star 1, computed with the Loveridge et al. (2011) fit including winds. | `Lambda_Loveridge_Winds(1)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_loveridge_winds2` | - | 2 | Common-envelope lambda parameter of star 2, computed with the Loveridge et al. (2011) fit including winds. | `Lambda_Loveridge_Winds(2)` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `lambda_nanjing1` | - | 2 | Envelope binding energy parameter lambda calculated as per the COMPAS documentation. | `Lambda_Nanjing(1)` |  | to_check |
| `lambda_nanjing2` | - | 2 | Envelope binding energy parameter lambda calculated as per the COMPAS documentation. | `Lambda_Nanjing(2)` |  | to_check |
| `luminosity1_before_ce` | Lsun | 2 | Luminosity at the onset of unstable RLOF leading to the CE. | `Luminosity<CE(1)` (Lsun) |  | to_check |
| `luminosity2_before_ce` | Lsun | 2 | Luminosity at the onset of unstable RLOF leading to the CE. | `Luminosity<CE(2)` (Lsun) |  | to_check |
| `mt_history` | - | 2 | Indicator of mass transfer history for the binary. Will be printed as one of:.. list-table:: :widths: 35 5 :header-rows: 0 :class: aligned-text | `MT_History` |  | to_check |
| `mass1_before_ce` | Msun | 2 | Mass of the primary star immediately prior to common envelope event. | `Mass(1)<CE` (Msun) |  | to_check |
| `mass1_after_ce` | Msun | 2 | Mass of the primary star immediately following common envelope event. | `Mass(1)>CE` (Msun) |  | to_check |
| `mass2_before_ce` | Msun | 2 | Mass of the secondary star immediately prior to common envelope event. | `Mass(2)<CE` (Msun) |  | to_check |
| `mass2_after_ce` | Msun | 2 | Mass of the secondary star immediately following common envelope event. | `Mass(2)>CE` (Msun) |  | to_check |
| `mass_convective_env1` | Msun | 2 | Envelope mass calculated using Picker2024. | `Mass_Convective_Env(1)` (Msun) |  | to_check |
| `mass_convective_env2` | Msun | 2 | Envelope mass calculated using Picker2024. | `Mass_Convective_Env(2)` (Msun) |  | to_check |
| `mass_env1` | Msun | 2 | Envelope mass calculated using Hurley2000. | `Mass_Env(1)` (Msun) |  | to_check |
| `mass_env2` | Msun | 2 | Envelope mass calculated using Hurley2000. | `Mass_Env(2)` (Msun) |  | to_check |
| `merger` | - | 2 | Flag to indicate the stars merged (were touching) during evolution. | `Merger` |  | to_check |
| `optimistic_ce` | - | 2 | Flag that returns TRUE if a radiative-envelope donor survives the CE (requires --common-envelope-allow-radiative-envelope-survive TRUE). | `Optimistic_CE` |  | to_check |
| `rlof1` | - | 2 | Flag to indicate whether the star is currently undergoing Roche Lobe overflow. | `RLOF(1)` |  | to_check |
| `rlof2` | - | 2 | Flag to indicate whether the star is currently undergoing Roche Lobe overflow. | `RLOF(2)` |  | to_check |
| `radius1_before_ce` | Rsun | 2 | Radius of the primary star at the onset of RLOF leading to the common-envelope episode. | `Radius(1)<CE` (Rsun) |  | to_check |
| `radius1_after_ce` | Rsun | 2 | Radius of the primary star immediately following common envelope event. | `Radius(1)>CE` (Rsun) |  | to_check |
| `radius2_before_ce` | Rsun | 2 | Radius of the secondary star at the onset of RLOF leading to the common-envelope episode. | `Radius(2)<CE` (Rsun) |  | to_check |
| `radius2_after_ce` | Rsun | 2 | Radius of the secondary star immediately following common envelope event. | `Radius(2)>CE` (Rsun) |  | to_check |
| `record_type` | - | 2 | COMPAS record type of this row (which kind of record was written). | `Record_Type` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `roche_lobe1_before_ce` | Rsun | 2 | Roche radius of the primary star at the onset of RLOF leading to the common-envelope episode. | `RocheLobe(1)<CE` (Rsun) |  | to_check |
| `roche_lobe1_after_ce` | Rsun | 2 | Roche radius of the primary star immediately following common envelope event. | `RocheLobe(1)>CE` (Rsun) |  | to_check |
| `roche_lobe2_before_ce` | Rsun | 2 | Roche radius of the secondary star at the onset of RLOF leading to the common-envelope episode. | `RocheLobe(2)<CE` (Rsun) |  | to_check |
| `roche_lobe2_after_ce` | Rsun | 2 | Roche radius of the secondary star immediately following common envelope event. | `RocheLobe(2)>CE` (Rsun) |  | to_check |
| `semi_major_axis_before_ce` | AU | 2 | Semi-major axis at the onset of RLOF leading to the common-envelope episode. | `SemiMajorAxis<CE` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. | to_check |
| `semi_major_axis_after_ce` | AU | 2 | Semi-major axis immediately following common envelope event. | `SemiMajorAxis>CE` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. | to_check |
| `semi_major_axis_stage1_after_ce` | AU | 2 | Semi-major axis immediately following stage 1 of a 2-stage common envelope event (zero for other common envelope prescriptions). | `SemiMajorAxisStage1>CE` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. | to_check |
| `simultaneous_rlof` | - | 2 | Flag to indicate that both stars are undergoing RLOF. | `Simultaneous_RLOF` |  | to_check |
| `stellar_type1_after_ce` | - | 2 | Stellar type (per Hurley2000). | `Stellar_Type(1)` |  | to_check |
| `stellar_type1_before_ce` | - | 2 | Stellar type (per Hurley2000) of the primary star at the onset of RLOF leading to the common-envelope episode. | `Stellar_Type(1)<CE` |  | to_check |
| `stellar_type2_after_ce` | - | 2 | Stellar type (per Hurley2000). | `Stellar_Type(2)` |  | to_check |
| `stellar_type2_before_ce` | - | 2 | Stellar type (per Hurley2000) of the secondary star at the onset of RLOF leading to the common-envelope episode. | `Stellar_Type(2)<CE` |  | to_check |
| `tau_circ` | Myr | 2 | Tidal circularisation timescale | `Tau_Circ` (Myr) |  | to_check |
| `tau_dynamical1_before_ce` | Myr | 2 | Dynamical timescale immediately prior to common envelope event. | `Tau_Dynamical<CE(1)` (Myr) |  | to_check |
| `tau_dynamical2_before_ce` | Myr | 2 | Dynamical timescale immediately prior to common envelope event. | `Tau_Dynamical<CE(2)` (Myr) |  | to_check |
| `tau_radial1_before_ce` | Myr | 2 | e-folding time of stellar radius immediately following common envelope event. | `Tau_Radial<CE(1)` (Myr) |  | to_check |
| `tau_radial2_before_ce` | Myr | 2 | e-folding time of stellar radius immediately following common envelope event. | `Tau_Radial<CE(2)` (Myr) |  | to_check |
| `tau_sync1` | Myr | 2 | Tidal synchronisation timescale for the primary star. | `Tau_Sync(1)` (Myr) |  | to_check |
| `tau_sync2` | Myr | 2 | Tidal synchronisation timescale for the secondary star. | `Tau_Sync(2)` (Myr) |  | to_check |
| `tau_thermal1_before_ce` | Myr | 2 | Thermal timescale at the onset of the unstable RLOF leading to the CE. | `Tau_Thermal<CE(1)` (Myr) |  | to_check |
| `tau_thermal2_before_ce` | Myr | 2 | Thermal timescale at the onset of the unstable RLOF leading to the CE. | `Tau_Thermal<CE(2)` (Myr) |  | to_check |
| `teff1_before_ce` | K | 2 | Effective temperature at the unstable RLOF leading to the CE. | `Teff<CE(1)` (K) |  | to_check |
| `teff2_before_ce` | K | 2 | Effective temperature at the unstable RLOF leading to the CE. | `Teff<CE(2)` (K) |  | to_check |
| `time_ce` | Myr | 2 | Time since ZAMS. | `Time` (Myr) |  | to_check |
| `zeta_lobe` | - | 2 | The logarithmic derivative of Roche lobe radius with respect to donor mass for q=\frac{Md}{Ma} at the onset of the RLOF. | `Zeta_Lobe` |  | to_check |
| `zeta_star` | - | 2 | Mass-radius exponent of the star at the onset of the RLOF. Calculated differently based on the value of program option --zeta-prescription | `Zeta_Star` |  | to_check |

## `supernovae`

One row = one supernova; a binary can have two rows.

Names in data files: `BSE_Supernovae`, `Supernovae`.

Optional: many published files do not include it. In the column names, '_sn' refers to the star that exploded and '_cp' to its companion. 'Supernovae' is an older COMPAS name (seen in riley-2021-che).

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary. | `SEED` |  | to_check |
| `applied_kick_magnitude_sn` | km s^-1 | 2 | Magnitude of natal kick received during a supernova. Calculated using the drawn kick magnitude. | `Applied_Kick_Magnitude(SN)` (km s^-1) |  | to_check |
| `component_speed_cp` | km s^-1 | 2 | Speed of the companion star (the star that did not explode) after the supernova. | `ComponentSpeed(CP)` (km s^-1) | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `component_speed_sn` | km s^-1 | 2 | Speed of the star that exploded (now a compact object) after the supernova. | `ComponentSpeed(SN)` (km s^-1) | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `drawn_kick_magnitude_sn` | km s^-1 | 2 | Magnitude of natal kick without accounting for fallback. Supplied by user in grid file or drawn from distribution (default). This value is used to calculate the actual kick magnitude. | `Drawn_Kick_Magnitude(SN)` (km s^-1) |  | to_check |
| `eccentricity_after_sn` | - | 2 | Orbital eccentricity. | `Eccentricity` |  | to_check |
| `eccentricity_before_sn` | - | 2 | Eccentricity of the binary immediately prior to supernova event. | `Eccentricity<SN` |  | to_check |
| `experienced_rlof_sn` | - | 2 | Flag to indicate whether the star has overflowed its Roche Lobe at any time prior to the current timestep. | `Experienced_RLOF(SN)` |  | to_check |
| `fallback_fraction_sn` | - | 2 | Fallback fraction during a supernova. | `Fallback_Fraction(SN)` |  | to_check |
| `is_hydrogen_poor_sn` | - | 2 | Flag to indicate if the star is hydrogen poor. | `Is_Hydrogen_Poor(SN)` |  | to_check |
| `mt_donor_history_sn` | - | 2 | A list of all of the stellar types from which the current star was a Mass Transfer donor. This can be readily converted into the different cases of Mass Transfer, depending on the working definition. The output string is formatted as #-#-#... where each # represents a stellar type, in chronological order. E.g, 2-8 means the star was an MT donor as a HG (stellar type 2) star, and later as a HeHG (stellar type 8) star. | `MT_Donor_Hist(SN)` |  | to_check |
| `mass_cp` | Msun | 2 | Mass. | `Mass(CP)` (Msun) |  | to_check |
| `mass_sn` | Msun | 2 | Mass. | `Mass(SN)` (Msun) |  | to_check |
| `co_core_mass_at_cc_sn` | Msun | 2 | Carbon-Oxygen core mass immediately prior to a supernova. | `Mass_CO_Core@CO(SN)` (Msun) |  | to_check |
| `core_mass_at_cc_sn` | Msun | 2 | Core mass immediately prior to a supernova. | `Mass_Core@CO(SN)` (Msun) |  | to_check |
| `he_core_mass_at_cc_sn` | Msun | 2 | Helium core mass immediately prior to a supernova. | `Mass_He_Core@CO(SN)` (Msun) |  | to_check |
| `total_mass_at_cc_sn` | Msun | 2 | Total mass of the star at the beginning of a supernova event. | `Mass_Total@CO(SN)` (Msun) |  | to_check |
| `orb_velocity_before_sn` | km s^-1 | 2 | Orbital velocity of the binary just before the supernova. | `Orb_Velocity<SN` (km s^-1) | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `orbital_am_vector_x_after_sn` | - | 2 | x-component of the normalized orbital AM unit vector, calculated after a SN in the birth reference frame (with z parallel to birth orbital AM, and x parallel to the LRL vector) | `Orbital_AM_Vector>SN_X` |  | to_check |
| `orbital_am_vector_y_after_sn` | - | 2 | y-component of the normalized orbital AM unit vector, calculated after a SN in the birth reference frame (with z parallel to birth orbital AM, and x parallel to the LRL vector) | `Orbital_AM_Vector>SN_Y` |  | to_check |
| `orbital_am_vector_z_after_sn` | - | 2 | z-component of the normalized orbital AM unit vector, calculated after a SN in the birth reference frame (with z parallel to birth orbital AM, and x parallel to the LRL vector) | `Orbital_AM_Vector>SN_Z` |  | to_check |
| `core_radius_at_cc_sn` | Rsun | 2 | Core radius immediately prior to a supernova. | `Radius_Core@CO(SN)` (Rsun) |  | to_check |
| `total_radius_at_cc_sn` | Rsun | 2 | Total radius of the star at the beginning of a supernova event. | `Radius_Total@CO(SN)` (Rsun) |  | to_check |
| `record_type` | - | 2 | COMPAS record type of this row (which kind of record was written). | `Record_Type` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `sn_kick_mean_anomaly_sn` | - | 2 | Mean anomaly of supernova kick. Supplied by user in grid file, default = random number drawn from [0..2π). | `SN_Kick_Mean_Anomaly(SN)` |  | to_check |
| `sn_kick_phi_sn` | - | 2 | Angle between 'x' and 'y', both in the orbital plane of supernovae vector (rad). Supplied by user in grid file, default = random number drawn from [0..2π). | `SN_Kick_Phi(SN)` |  | to_check |
| `sn_kick_theta_sn` | - | 2 | Angle between the orbital plane and the ’z’ axis of supernovae vector (rad). Supplied by user in grid file, default = drawn from distribution specified by program option --kick direction. | `SN_Kick_Theta(SN)` |  | to_check |
| `sn_orbit_inclination_angle` | - | 2 | Angle between the orbital planes before and after the supernova. | `SN_Orbit_Inclination_Angle` | Not in the COMPAS documentation; description written by GROWL. | to_check |
| `sn_type_sn` | - | 2 | The type of supernova event currently being experienced by the star. Printed as one of.. list-table:: :widths: 20 10 :header-rows: 0 :class: aligned-text | `SN_Type(SN)` |  | to_check |
| `semi_major_axis_after_sn` | AU | 2 | Semi-major axis. | `SemiMajorAxis` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. COMPAS can write this column in AU or Rsun (check the units attribute). | to_check |
| `semi_major_axis_before_sn` | AU | 2 | Semi-major axis immediately prior to supernova event. | `SemiMajorAxis<SN` (Rsun) | COMPAS writes this column in Rsun; GROWL stores it in AU. COMPAS can write this column in AU or Rsun (check the units attribute). | to_check |
| `stellar_type_cp` | - | 2 | Stellar type (per Hurley2000). | `Stellar_Type(CP)` |  | to_check |
| `stellar_type_sn` | - | 2 | Stellar type (per Hurley2000). | `Stellar_Type(SN)` |  | to_check |
| `stellar_type_prev_sn` | - | 2 | Stellar type (per Hurley2000) at previous timestep. | `Stellar_Type_Prev(SN)` |  | to_check |
| `supernova_state` | - | 2 | Indicates which star(s) went supernova. Will be printed as one of:.. list-table:: :widths: 45 5 :header-rows: 0 :class: aligned-text | `Supernova_State` |  | to_check |
| `systemic_speed` | km s^-1 | 2 | Post-supernova systemic (centre-of-mass) speed. | `SystemicSpeed` (km s^-1) |  | to_check |
| `systemic_velocity_x` | km s^-1 | 2 | Post-supernova systemic (centre-of-mass) velocity in x-direction. | `SystemicVelocityX` (km s^-1) |  | to_check |
| `systemic_velocity_y` | km s^-1 | 2 | Post-supernova systemic (centre-of-mass) velocity in y-direction. | `SystemicVelocityY` (km s^-1) |  | to_check |
| `systemic_velocity_z` | km s^-1 | 2 | Post-supernova systemic (centre-of-mass) velocity in z-direction. | `SystemicVelocityZ` (km s^-1) |  | to_check |
| `time_sn` | Myr | 2 | Time since ZAMS. | `Time` (Myr) |  | to_check |
| `unbound` | - | 2 | Flag to indicate the binary is unbound (or has become unbound after a supernova event). | `Unbound` |  | to_check |

## `rates`

One row = one double compact object included in the cosmic integration (see dco_mask).

Names in data files: `Rates_*`.

Optional: most data files do not have pre-computed rates. They are added after the simulation by the authors' cosmic-integration code, not by COMPAS; the COMPAS group name encodes the star formation history parameters used. If a file has them, they are a published answer to check our own cosmic integration against (Task 8).

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `dco_mask` | - | 1 | One entry per row of `double_compact_objects`: True if that double compact object is included in the rates below. | `DCOmask` in vanson-2023-sfrd | The rows of merger_rate follow the True entries of dco_mask, in order. | to_check |
| `redshift_bin_edges` | - | 1 | Edges of the redshift bins of merger_rate (one more entry than merger_rate has columns). | `redshifts` in vanson-2023-sfrd |  | to_check |
| `merger_rate` | Gpc^-3 yr^-1 | 1 | Merger rate density contributed by each double compact object (rows), averaged over each redshift bin (columns). | `merger_rate` (Gpc^-3 yr^-1) in vanson-2023-sfrd |  | to_check |
| `merger_rate_z0` | Gpc^-3 yr^-1 | 1 | Merger rate density contributed by each double compact object today (z = 0). | `merger_rate_z0` (Gpc^-3 yr^-1) in vanson-2023-sfrd |  | to_check |

## Columns added for cosmic integration (Task 8)

This column is not expected in the data files. It is computed and added to every double-compact-object table that is prepared for cosmic integration with SSPC (`input_data/<name>`, see below):

| Column | Unit | Description | Notes | Status |
|---|---|---|---|---|
| `formation_efficiency_per_solar_mass` | Msun^-1 | eta_i = w_i / (N_j * M_rep): how many systems like this one form per solar mass of star formation in this system's metallicity bin j. The metallicity bin edges are stored in the file (growl/metallicity_bin_edges) and a cosmic integration must use the same edges. | Depends on the metallicity bins and on the sampling setup stored in the file's growl metadata. | to_check |

## Layout of a file prepared for SSPC

One HDF5 file per submodel, laid out so that SSPC (syntheticstellarpopconvolve) can use it directly as its input/output file:

```
input_data/<name>        pandas table (format='table'), one per sample, e.g. BBH, BHNS, BNS
                         attrs['units']: JSON {column: unit}
config/                  empty; SSPC stores its configuration here
growl/                   attrs['metadata']: JSON (dataset, submodel, sampling setup, M_rep, ...)
growl/metallicity_bin_edges   linear Z edges used for formation_efficiency_per_solar_mass
growl/n_systems_per_bin       simulated binaries per metallicity bin (N_j)
growl/mass_formed_per_bin     N_j * M_rep [Msun]
output_data/             written by SSPC
```

In SSPC, point `data_column_dict` at `formation_efficiency_per_solar_mass` (`normalized_yield`), `delay_time` (Myr) and `metallicity_zams`, and use `growl/metallicity_bin_edges` as the metallicity bin edges of the star formation history.
