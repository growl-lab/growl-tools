"""Read a dataset's HDF5 file under the GROWL standard names, and write the file prepared for
cosmic integration with SSPC.

The standard names, units and known aliases live in :mod:`growl_tools.standard_columns`; the
comparison of a file with that list (Task 5 of the GROWL Task Force) is in
:mod:`growl_tools.check_columns`.
"""
import fnmatch
import json
import os

import h5py
import numpy as np

from .standard_columns import (STANDARD_COLUMNS, STANDARD_GROUPS, STANDARD_COLUMNS_VERSION,
                               DERIVED_COLUMNS, alias_names, group_names)

GROWL_FILE_VERSION = "0.1-draft"

SSPC_DATA_COLUMNS = {
    "normalized_yield": "formation_efficiency_per_solar_mass",
    "delay_time": ("delay_time", "Myr"),
    "metallicity": "metallicity_zams",
}
"""What to put in SSPC's ``data_column_dict`` for a GROWL file. For delay_time SSPC needs an
astropy unit: ``{"column_name": "delay_time", "unit": astropy.units.Myr}``."""

# Multiplicative factors to convert a value stored in unit A into unit B: UNIT_FACTORS[(A, B)].
UNIT_FACTORS = {
    ("Gyr", "Myr"): 1e3, ("yr", "Myr"): 1e-6, ("kyr", "Myr"): 1e-3,
    ("Rsun", "AU"): 6.957e8 / 1.495978707e11, ("AU", "Rsun"): 1.495978707e11 / 6.957e8,
    ("km", "AU"): 1e3 / 1.495978707e11,
}


# Unit strings written by COMPAS (in the "units" attribute of each column), in GROWL notation.
COMPAS_UNIT_NAMES = {"Msol": "Msun", "Rsol": "Rsun", "Lsol": "Lsun", "kms^-1": "km s^-1",
                     "Msol/Myr": "Msun Myr^-1", "-": "", "Event": "", "State": "", "Count": "",
                     "AU": "AU", "Myr": "Myr", "erg": "erg", "K": "K", "Hz": "Hz"}


def unit_from_attribute(value):
    """GROWL unit string for a COMPAS "units" attribute (None if there is no attribute)."""
    if value is None:
        return None
    if isinstance(value, bytes):
        value = value.decode()
    value = str(value).strip()
    return COMPAS_UNIT_NAMES.get(value, value)


def convert_units(values, from_unit, to_unit):
    """Convert ``values`` from ``from_unit`` to ``to_unit`` (no-op if the units are equal)."""
    if from_unit == to_unit:
        return values
    try:
        return np.asarray(values) * UNIT_FACTORS[(from_unit, to_unit)]
    except KeyError:
        raise ValueError(f"no conversion from {from_unit!r} to {to_unit!r}; "
                         "add it to growl_tools.standard_format.UNIT_FACTORS") from None


def find_group(file_groups, standard_group):
    """Return (name in the file, how it matched) for a standard group, or (None, "missing").

    ``how`` is "standard" (the file uses the standard name) or "alias"."""
    for i, pattern in enumerate(group_names(standard_group)):
        for g in file_groups:
            if fnmatch.fnmatchcase(g, pattern):
                return g, ("standard" if i == 0 else "alias")
    return None, "missing"


def find_column(file_columns, standard_group, column):
    """Return (name in the file, unit in the file) for a standard column, or (None, None)."""
    if column in file_columns:
        return column, STANDARD_COLUMNS[standard_group][column]["unit"]
    for a in STANDARD_COLUMNS[standard_group][column]["aliases"]:
        if a["name"] in file_columns:
            return a["name"], a["unit"]
    return None, None


def read_standard(path, group, columns=None):
    """Read one group of a dataset file into a pandas DataFrame with standard names and units.

    ``group`` is a standard group name (e.g. "double_compact_objects"); the names the file uses
    for groups and columns (the aliases in the standard list) are found automatically, and values
    are converted to the standard unit. ``columns`` (standard names) limits what is read; by
    default every standard column in the file is read. Columns that are not in the standard list
    are not read: check them with :mod:`growl_tools.check_columns`. Byte strings are decoded.
    """
    import pandas as pd

    std_cols = STANDARD_COLUMNS[group]
    wanted = list(std_cols) if columns is None else list(columns)
    unknown = [c for c in wanted if c not in std_cols]
    if unknown:
        raise KeyError(f"not standard columns of {group}: {unknown}")
    data = {}
    with h5py.File(path, "r") as f:
        g_file, _ = find_group([g for g in f.keys() if isinstance(f[g], h5py.Group)], group)
        if g_file is None:
            raise KeyError(f"{path} has no group {group} (or any of its other names)")
        for name in wanted:
            col, unit = find_column(f[g_file], group, name)
            if col is None:
                if columns is not None:
                    raise KeyError(f"{path}: column {name} not found in {g_file}")
                continue
            values = f[g_file][col][()]
            if values.dtype.kind == "S":
                values = values.astype(str)
            else:
                values = convert_units(values, unit, std_cols[name]["unit"])
            data[name] = values
    return pd.DataFrame(data)


def _units_for(columns):
    units = {}
    for group_cols in STANDARD_COLUMNS.values():
        for name, info in group_cols.items():
            units.setdefault(name, info["unit"])
    units.update({name: info["unit"] for name, info in DERIVED_COLUMNS.items()})
    return {c: units.get(c, "") for c in columns}


def write_growl_file(path, tables, metadata, metallicity_bin_edges, n_systems_per_bin, m_rep,
                     overwrite=False):
    """Write a standardized GROWL file that SSPC can use as its input/output file.

    tables
        {name: DataFrame}, e.g. {"BBH": ..., "BHNS": ..., "BNS": ...}. Each table should hold
        standard columns (at least ``metallicity_zams`` and ``delay_time``) plus
        ``formation_efficiency_per_solar_mass`` (see standard_columns.DERIVED_COLUMNS).
    metadata
        JSON-serialisable dict: dataset name, submodel, sampling setup (SamplingSetup.to_dict()),
        how M_rep was computed, number of simulated binaries, who made the file, ...
    metallicity_bin_edges, n_systems_per_bin, m_rep
        exactly what was used to compute formation_efficiency_per_solar_mass.
    """
    if os.path.exists(path) and not overwrite:
        raise FileExistsError(f"{path} exists; pass overwrite=True to replace it")
    required = ["metallicity_zams", "delay_time"] + list(DERIVED_COLUMNS)
    missing = {name: [c for c in required if c not in df.columns] for name, df in tables.items()}
    missing = {k: v for k, v in missing.items() if v}
    if missing:
        raise ValueError(f"tables are missing columns needed for SSPC: {missing}")
    edges = np.asarray(metallicity_bin_edges, dtype=float)
    n_per_bin = np.asarray(n_systems_per_bin, dtype=float)
    if len(n_per_bin) != len(edges) - 1:
        raise ValueError("n_systems_per_bin needs one entry per metallicity bin")

    with h5py.File(path, "w") as f:           # the groups SSPC requires, plus GROWL's own
        f.create_group("input_data")
        f.create_group("config")
        f.attrs["growl_file_version"] = GROWL_FILE_VERSION
        f.attrs["growl_standard_columns_version"] = STANDARD_COLUMNS_VERSION
        g = f.create_group("growl")
        g.attrs["metadata"] = json.dumps({**metadata, "m_rep_Msun": float(m_rep)})
        g["metallicity_bin_edges"] = edges
        g["n_systems_per_bin"] = n_per_bin
        g["mass_formed_per_bin"] = n_per_bin * m_rep
        g["mass_formed_per_bin"].attrs["unit"] = "Msun"

    for name, df in tables.items():
        df = df.copy()
        for c in df.columns:                   # PyTables 'table' format cannot store bytes
            if df[c].dtype == object and len(df) and isinstance(df[c].iloc[0], bytes):
                df[c] = df[c].str.decode("utf-8")
        df.reset_index(drop=True).to_hdf(path, key=f"input_data/{name}", format="table",
                                         mode="a")
        with h5py.File(path, "a") as f:
            f[f"input_data/{name}"].attrs["units"] = json.dumps(_units_for(df.columns))


def read_growl_metadata(path):
    """Return (metadata dict, metallicity_bin_edges, n_systems_per_bin) of a GROWL file."""
    with h5py.File(path, "r") as f:
        g = f["growl"]
        return (json.loads(g.attrs["metadata"]), g["metallicity_bin_edges"][()],
                g["n_systems_per_bin"][()])
