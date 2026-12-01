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
| `mass1_zams` | Msun | 1 | Birth (zero-age main sequence, ZAMS) mass of star 1, the initially more massive star. | `Mass@ZAMS(1)` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass2_zams` | Msun | 1 | Birth (ZAMS) mass of star 2, the initially less massive star. | `Mass@ZAMS(2)` (Msun) in vanson-2023-sfrd |  | to_check |
| `metallicity_zams` | - | 1 | Birth metallicity Z: the mass fraction of elements heavier than helium. Both stars have the same Z. | `Metallicity@ZAMS(1)` in vanson-2023-sfrd | Solar is Z ~ 0.0142 (Asplund+2009) in recent COMPAS versions; older papers use 0.02. Check which one your paper uses. | to_check |
| `semi_major_axis_zams` | AU | 1 | Initial semi-major axis of the orbit. | `SemiMajorAxis@ZAMS` (AU) | Not in the tutorial file; added as tier 1 because it sets the initial conditions. Some codes store the orbital period instead. | to_check |
| `stellar_type1_zams` | - | 1 | Stellar type of star 1 at birth, as a Hurley et al. (2000) code (1 = main-sequence star; 16 = chemically homogeneous star in COMPAS). | `Stellar_Type@ZAMS(1)` in vanson-2023-sfrd |  | to_check |
| `stellar_type2_zams` | - | 1 | Stellar type of star 2 at birth (Hurley et al. 2000 code). | `Stellar_Type@ZAMS(2)` in vanson-2023-sfrd |  | to_check |

## `double_compact_objects`

One row = one binary that formed a double compact object (BH+BH, BH+NS or NS+NS).

Names in data files: `BSE_Double_Compact_Objects`, `DoubleCompactObjects`.

'DoubleCompactObjects' is the older COMPAS name (seen in vanson-2022-weightymatter).

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary; the same as in `systems`. | `SEED` in vanson-2023-sfrd |  | to_check |
| `mass1_dco` | Msun | 1 | Mass of the compact object (black hole or neutron star) that star 1 became. | `Mass(1)` (Msun) in vanson-2023-sfrd | Star 1 is the initially more massive star, NOT necessarily the heavier compact object. Use max(mass1_dco, mass2_dco) for the primary mass m1. | to_check |
| `mass2_dco` | Msun | 1 | Mass of the compact object that star 2 became. | `Mass(2)` (Msun) in vanson-2023-sfrd |  | to_check |
| `stellar_type1_dco` | - | 1 | Final stellar type of star 1 (Hurley et al. 2000 code): 13 = neutron star, 14 = black hole. | `Stellar_Type(1)` in vanson-2023-sfrd |  | to_check |
| `stellar_type2_dco` | - | 1 | Final stellar type of star 2 (13 = neutron star, 14 = black hole). | `Stellar_Type(2)` in vanson-2023-sfrd |  | to_check |
| `metallicity_zams` | - | 1 | Birth metallicity Z of the binary (copied here so the table can be used on its own). | `Metallicity@ZAMS(1)` in vanson-2023-sfrd |  | to_check |
| `dco_formation_time` | Myr | 1 | Time from the birth of the binary to the formation of the double compact object (the second supernova). | `Time` (Myr) in vanson-2023-sfrd |  | to_check |
| `coalescence_time` | Myr | 1 | Time from the formation of the double compact object to its merger by gravitational-wave emission. The delay time is dco_formation_time + coalescence_time. | `Coalescence_Time` (Myr) in vanson-2023-sfrd | Computed with Peters (1964); non-merging systems can have very large values. | to_check |
| `merges_hubble_time` | - | 1 | 1 if the double compact object merges within the age of the Universe (a Hubble time), else 0. | `Merges_Hubble_Time` in vanson-2023-sfrd | Check whether the code compares the coalescence time or the full delay time with the Hubble time. | to_check |
| `n_common_envelopes` | - | 1 | Number of common-envelope events the binary went through. 0 means only stable mass transfer (or none). | `CE_Event_Counter` in vanson-2023-sfrd |  | to_check |
| `optimistic_ce` | - | 1 | 1 if the binary survived a common envelope with a Hertzsprung-gap donor. Kept in the 'optimistic' CE assumption, removed in the 'pessimistic' one. | `Optimistic_CE` in vanson-2023-sfrd |  | to_check |
| `immediate_rlof_after_ce` | - | 1 | 1 if a star filled its Roche lobe straight after a common envelope. These systems are usually treated as mergers and removed. | `Immediate_RLOF>CE` in vanson-2023-sfrd |  | to_check |
| `mt_donor_history1` | - | 1 | Stellar types of star 1 each time it was a mass-transfer donor, as a string of Hurley type codes (e.g. '2-4'). | `MT_Donor_Hist(1)` in vanson-2023-sfrd | Stored as a byte string in COMPAS files. | to_check |
| `mt_donor_history2` | - | 1 | The same as mt_donor_history1, for star 2. | `MT_Donor_Hist(2)` in vanson-2023-sfrd |  | to_check |
| `weight` | - | 1 | Statistical weight of the binary from adaptive importance sampling (e.g. STROOPWAFEL). Sum weights instead of counting rows. | `mixture_weight` in vanson-2023-sfrd | Not standard COMPAS output: added by the sampling code. A fairly sampled dataset has no weight column (every weight is 1). | to_check |

## `mass_transfer`

One row = one mass-transfer event (Roche-lobe overflow); a binary can have several rows.

Names in data files: `BSE_RLOF`.

Has no weight column: take the weight from the binary's seed.

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `seed` | - | 1 | Unique ID of the binary. | `SEED` in vanson-2023-sfrd |  | to_check |
| `mt_event_number` | - | 1 | Number of this mass-transfer event within the binary's life (1 = first). | `MT_Event_Counter` in vanson-2023-sfrd |  | to_check |
| `ce_after_mt` | - | 1 | 1 if this mass-transfer event ended in a common envelope (it was unstable). | `CEE>MT` in vanson-2023-sfrd |  | to_check |
| `rlof1_after_mt` | - | 1 | 1 if star 1 still overflows its Roche lobe after this event. | `RLOF(1)>MT` in vanson-2023-sfrd |  | to_check |
| `rlof2_after_mt` | - | 1 | 1 if star 2 still overflows its Roche lobe after this event. | `RLOF(2)>MT` in vanson-2023-sfrd |  | to_check |
| `mass1_before_mt` | Msun | 1 | Mass of star 1 just before this event. | `Mass(1)<MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass1_after_mt` | Msun | 1 | Mass of star 1 just after this event. | `Mass(1)>MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass2_before_mt` | Msun | 1 | Mass of star 2 just before this event. | `Mass(2)<MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `mass2_after_mt` | Msun | 1 | Mass of star 2 just after this event. | `Mass(2)>MT` (Msun) in vanson-2023-sfrd |  | to_check |
| `eccentricity_before_mt` | - | 1 | Orbital eccentricity just before this event. | `Eccentricity<MT` in vanson-2023-sfrd |  | to_check |
| `eccentricity_after_mt` | - | 1 | Orbital eccentricity just after this event. | `Eccentricity>MT` in vanson-2023-sfrd |  | to_check |

## `rates`

One row = one double compact object included in the cosmic integration (see dco_mask).

Names in data files: `Rates_*`.

Added after the simulation by the cosmic-integration code, not by COMPAS. The COMPAS group name encodes the star formation rate density parameters.

| Column | Unit | Tier | Description | Names in data files | Notes | Status |
|---|---|---|---|---|---|---|
| `dco_mask` | - | 1 | One entry per row of `double_compact_objects`: True if that double compact object is included in the rates below. | `DCOmask` in vanson-2023-sfrd | The rows of merger_rate follow the True entries of dco_mask, in order. | to_check |
| `redshift_bin_edges` | - | 1 | Edges of the redshift bins of merger_rate (one more entry than merger_rate has columns). | `redshifts` in vanson-2023-sfrd |  | to_check |
| `merger_rate` | Gpc^-3 yr^-1 | 1 | Merger rate density contributed by each double compact object (rows), averaged over each redshift bin (columns). | `merger_rate` (Gpc^-3 yr^-1) in vanson-2023-sfrd |  | to_check |
| `merger_rate_z0` | Gpc^-3 yr^-1 | 1 | Merger rate density contributed by each double compact object today (z = 0). | `merger_rate_z0` (Gpc^-3 yr^-1) in vanson-2023-sfrd |  | to_check |

## Columns added by GROWL

Every double-compact-object table prepared for cosmic integration (`input_data/<name>`, see below) also has:

| Column | Unit | Description | Notes | Status |
|---|---|---|---|---|
| `delay_time` | Myr | Time from the birth of the binary to its merger: dco_formation_time + coalescence_time. |  | to_check |
| `metallicity` | - | Birth metallicity Z (copy of metallicity_zams). |  | to_check |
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

In SSPC, point `data_column_dict` at `formation_efficiency_per_solar_mass` (`normalized_yield`), `delay_time` (Myr) and `metallicity`, and use `growl/metallicity_bin_edges` as the metallicity bin edges of the star formation history.
