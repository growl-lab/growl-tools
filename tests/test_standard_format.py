import json
from pathlib import Path

import h5py
import numpy as np
import pytest

from growl_tools.standard_columns import (STANDARD_COLUMNS, STANDARD_GROUPS, iter_columns,
                                          standard_columns_markdown)
from growl_tools.standard_format import (convert_units, read_standard, write_growl_file,
                                         read_growl_metadata)

REQUIRED_FIELDS = {"dtype", "unit", "description", "aliases", "tier", "expected_range", "notes",
                   "status"}
TUTORIAL_FILE = Path("~/Projects/GitHub/GROWL-catalog-public/onboarding_growl/data/"
                     "vanSon2022_data/COMPAS_Output_wWeights.h5").expanduser()


def test_every_column_is_documented():
    assert set(STANDARD_COLUMNS) == set(STANDARD_GROUPS)
    for group, name, info in iter_columns():
        assert set(info) == REQUIRED_FIELDS, (group, name)
        assert name == name.lower() and " " not in name, (group, name)
        assert info["description"].strip(), (group, name)
        assert info["status"] in {"to_check", "checked"}, (group, name)
        assert info["tier"] in {1, 2}, (group, name)
        for a in info["aliases"]:
            assert set(a) == {"name", "unit", "seen_in"}, (group, name)


def test_docs_page_is_up_to_date():
    page = Path(__file__).parents[1] / "docs" / "standard_columns.md"
    assert page.read_text() == standard_columns_markdown() + "\n", \
        "run: python -m growl_tools.standard_columns > docs/standard_columns.md"


def test_convert_units():
    assert convert_units(2.0, "Gyr", "Myr") == pytest.approx(2000.0)
    assert convert_units(1.0, "Msun", "Msun") == 1.0
    with pytest.raises(ValueError):
        convert_units(1.0, "parsec", "Myr")


def test_read_standard_uses_aliases(tmp_path):
    pytest.importorskip("pandas")
    path = tmp_path / "toy.h5"
    with h5py.File(path, "w") as f:
        g = f.create_group("BSE_Double_Compact_Objects")
        g["Mass(1)"] = np.array([10.0, 20.0])
        g["MT_Donor_Hist(1)"] = np.array([b"2-4", b"1"])
    df = read_standard(path, "double_compact_objects")
    assert list(df.columns) == ["mass1_dco", "mt_donor_history1"]
    assert df["mt_donor_history1"].iloc[0] == "2-4"


@pytest.mark.skipif(not TUTORIAL_FILE.exists(), reason="tutorial file not available")
def test_read_standard_tutorial_file():
    df = read_standard(TUTORIAL_FILE, "systems", ["mass1_zams"])
    assert len(df) == 10_000_000 and df["mass1_zams"].min() >= 5.0


def test_write_growl_file_is_readable_like_sspc(tmp_path):
    pd = pytest.importorskip("pandas")
    pytest.importorskip("tables")
    df = pd.DataFrame({
        "mass1_dco": np.arange(10.0), "mt_donor_history1": np.array([b"2-4"] * 10, dtype=object),
        "delay_time": np.ones(10), "metallicity_zams": np.full(10, 1e-3),
        "formation_efficiency_per_solar_mass": np.full(10, 1e-5)})
    path = tmp_path / "growl.h5"
    write_growl_file(path, {"BBH": df}, {"dataset": "toy"}, [1e-4, 1e-3, 1e-2], [5, 5], 100.0)

    chunk = pd.read_hdf(path, "/input_data/BBH", start=3, stop=6)   # SSPC's chunked readout
    assert list(chunk["mass1_dco"]) == [3.0, 4.0, 5.0]
    assert chunk["mt_donor_history1"].iloc[0] == "2-4"
    with h5py.File(path, "r") as f:
        assert {"input_data", "config", "growl"} <= set(f.keys())        # SSPC needs the first two
        units = json.loads(f["input_data/BBH"].attrs["units"])
    assert units["mass1_dco"] == "Msun" and units["delay_time"] == "Myr"
    meta, edges, n_j = read_growl_metadata(path)
    assert meta["m_rep_Msun"] == 100.0 and len(edges) == 3 and list(n_j) == [5, 5]
    with pytest.raises(FileExistsError):
        write_growl_file(path, {"BBH": df}, {}, [1e-4, 1e-3, 1e-2], [5, 5], 100.0)
    with pytest.raises(ValueError):
        write_growl_file(path, {"BBH": df[["mass1_dco"]]}, {}, [1e-4, 1e-2], [5], 100.0,
                         overwrite=True)
