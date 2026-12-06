"""Cosmic integration of a standardized GROWL dataset with SSPC (Task 9 of the GROWL Task Force).

From the formation efficiencies of Task 8 (growl_tools.formation_efficiency.
compute_formation_efficiencies) and a metallicity-dependent star formation history, this computes
the merger rate density R(z) of BBH, BHNS and BNS, in Gpc^-3 yr^-1, and the contribution of every
double compact object to it (for example for the primary-mass distribution), using SSPC
(syntheticstellarpopconvolve; install the GROWL version with
``pip install git+https://github.com/FloorBroekgaarden/growl-syntheticstellarpopconvolve.git``).

The star formation history is the product of a Madau & Dickinson (2014)-like star formation rate
density psi(z) and a skewed log-normal metallicity distribution dP/dlnZ(z) (van Son et al. 2023).
Presets are in SFH_PRESETS; use the one (or the parameters) of the paper you are reproducing.
"""

import copy
import logging
import os

import numpy as np

SFH_PRESETS = {
    # van Son et al. (2023), Table 1 best fit to TNG100, rounded as in the name of the
    # pre-computed Rates group of their data (Zenodo 7612755)
    "vanson2023": {
        "sfrd": dict(a=0.02, b=1.48, c=4.45, d=5.9),
        "metallicity": dict(mu0=0.025, muz=-0.05, sigma0=1.125, sigmaz=0.05, alpha=-1.77),
    },
    # Neijssel et al. (2019), preferred model (log-normal, no skewness). Check the values
    # against the paper before using them.
    "neijssel2019": {
        "sfrd": dict(a=0.01, b=2.77, c=2.9, d=4.7),
        "metallicity": dict(mu0=0.035, muz=-0.23, sigma0=0.39, sigmaz=0.0, alpha=0.0),
    },
}

# convolution redshift bins: a narrow first bin for the rate today (centre z = 0.01), a bin
# centred on z = 0.2 (where LIGO-Virgo-KAGRA observe most BBH mergers), then steps of 0.4
DEFAULT_REDSHIFT_EDGES = np.r_[0.0, 0.02, 0.18, 0.22, np.arange(0.4, 6.41, 0.4)]


def madau_dickinson_sfrd(z, a, b, c, d):
    """Star formation rate density psi(z) = a (1+z)^b / (1 + ((1+z)/c)^d), in Msun/yr/Mpc^3."""
    z = np.asarray(z, dtype=float)
    return a * (1 + z) ** b / (1 + ((1 + z) / c) ** d)


def dP_dlnZ(lnZ, z, mu0, muz, sigma0, sigmaz, alpha):
    """Skewed log-normal metallicity distribution (van Son et al. 2023, sec. 2), dP/dlnZ.

    Returns an array of shape (len(z), len(lnZ)), normalised over lnZ at every redshift."""
    from scipy.stats import norm

    z = np.atleast_1d(z)[:, None]
    lnZ = np.atleast_1d(lnZ)[None, :]
    sigma = sigma0 * 10 ** (sigmaz * z)
    mean_Z = mu0 * 10 ** (muz * z)
    beta = alpha / np.sqrt(1 + alpha**2)
    mu = np.log(mean_Z / 2 / (np.exp(0.5 * sigma**2) * norm.cdf(beta * sigma)))
    x = (lnZ - mu) / sigma
    return 2 / sigma * norm.pdf(x) * norm.cdf(alpha * x)


def sspc_sfr_info(metallicity_bin_edges, sfh="vanson2023", redshift_bin_edges=None, n_sub=40):
    """The SFR_info dictionary for SSPC, on the same metallicity bins as the formation
    efficiencies (that is required for a correct result)."""
    import astropy.units as u

    params = SFH_PRESETS[sfh] if isinstance(sfh, str) else sfh
    z_edges = np.linspace(0, 10, 201) if redshift_bin_edges is None else redshift_bin_edges
    zc = 0.5 * (z_edges[1:] + z_edges[:-1])
    psi = madau_dickinson_sfrd(zc, **params["sfrd"]) * 1e9 * u.Msun / u.yr / u.Gpc**3
    Z_edges = np.asarray(metallicity_bin_edges, dtype=float)
    nb = len(Z_edges) - 1
    lnZ = np.concatenate(
        [np.linspace(np.log(Z_edges[j]), np.log(Z_edges[j + 1]), n_sub + 1)[:-1] for j in range(nb)]
        + [[np.log(Z_edges[-1])]]
    )
    centres = 0.5 * (lnZ[1:] + lnZ[:-1])
    P = dP_dlnZ(centres, zc, **params["metallicity"]) * np.diff(lnZ)[None, :]
    per_bin = P.reshape(len(zc), nb, n_sub).sum(axis=2)
    return {
        "redshift_bin_edges": z_edges,
        "starformation_rate_array": psi,
        "metallicity_bin_edges": Z_edges,
        "metallicity_distribution_array": per_bin / np.diff(Z_edges)[None, :],
    }


def run_cosmic_integration(
    fe_result,
    sspc_file,
    dco_types=("BBH", "BHNS", "BNS"),
    sfh="vanson2023",
    redshift_edges=None,
    cosmology=None,
    metadata=None,
    overwrite=False,
):
    """Run SSPC on the double compact objects of a formation-efficiency result (Task 8).

    Returns a dict with
      - "rates": a DataFrame with the merger rate density of each DCO type [Gpc^-3 yr^-1] at the
        centre of each redshift bin (column "z"),
      - "yields": {dco type: {z centre: per-system rate density}} aligned with the rows of
        "tables" (for example for the primary-mass distribution),
      - "tables": {dco type: DataFrame of the systems used}.
    """
    import astropy.units as u
    import h5py
    import pandas as pd
    from astropy.cosmology import Planck18
    from syntheticstellarpopconvolve import convolve, default_convolution_config, default_convolution_instruction

    from .standard_format import write_growl_file

    z_edges = DEFAULT_REDSHIFT_EDGES if redshift_edges is None else np.asarray(redshift_edges)
    dco = fe_result["dco"]
    tables = {}
    for t in dco_types:
        s = dco[dco.dco_type == t]
        if len(s):
            cols = [
                c
                for c in [
                    "seed",
                    "mass1_dco",
                    "mass2_dco",
                    "metallicity_zams",
                    "delay_time",
                    "weight",
                    "formation_efficiency_per_solar_mass",
                ]
                if c in s
            ]
            tables[t] = s[cols].reset_index(drop=True)
    if os.path.exists(sspc_file) and overwrite:
        os.remove(sspc_file)
    write_growl_file(
        sspc_file,
        tables,
        {
            **(metadata or {}),
            "sampling_setup": fe_result["setup"].to_dict(),
            "m_rep_method": fe_result["m_rep_method"],
            "n_simulated": int(fe_result["n_simulated"]),
            "n_systems_per_bin_is": fe_result["n_used_is"],
            "star_formation_history": sfh if isinstance(sfh, str) else "custom",
        },
        fe_result["edges"],
        fe_result["n_used"],
        fe_result["m_rep"],
    )

    tmp = os.path.join(os.path.dirname(os.path.abspath(sspc_file)), "sspc_tmp")
    os.makedirs(tmp, exist_ok=True)
    config = copy.copy(default_convolution_config)
    config["logger"].setLevel(logging.ERROR)
    config.update(
        output_filename=sspc_file,
        tmp_dir=tmp,
        time_type="redshift",
        redshift_interpolator_data_output_filename=os.path.join(tmp, "z_interpolator.p"),
        cosmology=cosmology or Planck18,
        multiprocessing=False,
        convolution_redshift_bin_edges=z_edges,
        SFR_info=sspc_sfr_info(fe_result["edges"], sfh),
    )
    config["convolution_instructions"] = [
        {
            **default_convolution_instruction,
            "convolution_type": "integrate",
            "input_data_name": t,
            "output_data_name": "rates",
            "data_column_dict": {
                "normalized_yield": "formation_efficiency_per_solar_mass",
                "delay_time": {"column_name": "delay_time", "unit": u.Myr},
                "metallicity": "metallicity_zams",
            },
        }
        for t in tables
    ]
    convolve(config=config)

    zc = 0.5 * (z_edges[1:] + z_edges[:-1])
    rates = {"z": zc}
    yields = {}
    with h5py.File(sspc_file, "r") as f:
        for t in tables:
            yields[t] = {}
            for z in zc:
                key = f"output_data/{t}/rates/convolution_results/{np.round(z, 4)}/yield"
                yields[t][z] = f[key][()] if key in f else np.zeros(len(tables[t]))
            rates[f"R_{t}"] = [yields[t][z].sum() for z in zc]
    return {"rates": pd.DataFrame(rates), "yields": yields, "tables": tables, "sfh": sfh}


def precomputed_rates(standard_file, dco_types=("BBH", "BHNS", "BNS")):
    """Merger rate density R(z) from the pre-computed `rates` group of a standardized file, if
    the data have one (the authors' own result), or None."""
    import h5py
    import pandas as pd

    from .formation_efficiency import dco_type

    with h5py.File(standard_file, "r") as f:
        if "rates" not in f:
            return None
        r, d = f["rates"], f["double_compact_objects"]
        mask = r["dco_mask"][()].astype(bool)
        types = dco_type(d["stellar_type1_dco"][()], d["stellar_type2_dco"][()])[mask]
        edges = r["redshift_bin_edges"][()]
        out = {"z": 0.5 * (edges[1:] + edges[:-1])}
        sums = {t: np.zeros(len(out["z"])) for t in dco_types}
        mr, mr0 = r["merger_rate"], r["merger_rate_z0"][()]
        for i in range(0, mr.shape[0], 200_000):
            block = mr[i : i + 200_000]
            for t in dco_types:
                sums[t] += block[types[i : i + 200_000] == t].sum(axis=0)
        z0 = {t: float(mr0[types == t].sum()) for t in dco_types}
        group = r.attrs.get("original_group", "")
    for t in dco_types:
        out[f"R_{t}"] = sums[t]
    return {"rates": pd.DataFrame(out), "R_z0": z0, "original_group": group}


def plot_merger_rates(result, path=None, published=None):
    """Merger rate density versus redshift, in Gpc^-3 yr^-1."""
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 4.5))
    colors = {"BBH": "#222222", "BHNS": "#0B5FA5", "BNS": "#C1272D"}
    r = result["rates"]
    for t in [c[2:] for c in r.columns if c.startswith("R_")]:
        ax.plot(r["z"], r[f"R_{t}"], "o-", color=colors.get(t), label=f"{t} (this work)")
        if published is not None and f"R_{t}" in published["rates"]:
            p = published["rates"]
            ax.plot(p["z"], p[f"R_{t}"], color=colors.get(t), alpha=0.4, lw=3, label=f"{t} (pre-computed in the data)")
    ax.set_yscale("log")
    ax.set_xlabel("merger redshift $z$")
    ax.set_ylabel(r"merger rate density [Gpc$^{-3}$ yr$^{-1}$]")
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig


def plot_m1_distribution(result, z=0.2, dco="BBH", path=None, bin_width=1.0):
    """Primary-mass distribution dR/dm1 at redshift z, in Gpc^-3 yr^-1 Msun^-1."""
    import matplotlib.pyplot as plt

    zc = min(result["yields"][dco], key=lambda x: abs(x - z))
    t = result["tables"][dco]
    m1 = np.maximum(t["mass1_dco"].values, t["mass2_dco"].values)
    y = result["yields"][dco][zc]
    bins = np.arange(0, m1.max() + bin_width, bin_width)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.hist(m1, bins=bins, weights=y / bin_width, histtype="step", lw=2, color="#222222")
    ax.set_yscale("log")
    ax.set_xlabel(r"primary mass $m_1$ [M$_\odot$]")
    ax.set_ylabel(r"$\mathrm{d}\mathcal{R}/\mathrm{d}m_1$ [Gpc$^{-3}$ yr$^{-1}$ M$_\odot^{-1}$]")
    ax.set_title(f"{dco} mergers at z = {zc:.2f}", loc="left")
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=150)
    return fig
