import csv
from pathlib import Path

import h5py
import numpy as np
import pytest

from growl_tools.check_columns import compare, main, scan_file

TUTORIAL_FILE = Path("~/Projects/GitHub/GROWL-catalog-public/onboarding_growl/data/"
                     "vanSon2022_data/COMPAS_Output_wWeights.h5").expanduser()


def _toy(path, extra_column="My_Custom_Column"):
    with h5py.File(path, "w") as f:
        dco = f.create_group("DoubleCompactObjects")            # older COMPAS group name
        dco["SEED"] = np.arange(4, dtype="uint64")
        dco["Mass(1)"] = np.array([5.0, 10.0, 20.0, 30.0])      # known alias
        dco["Mass2"] = np.array([4.0, 8.0, 15.0, 25.0])         # new name for Mass(2)
        dco["Stellar_Type(1)"] = np.array([14, 14, 13, 14], dtype="int32")
        dco[extra_column] = np.ones(4)                          # not in the standard list
        f.create_group("BSE_Pulsar_Evolution")["SEED"] = np.arange(2)  # group not in the standard list


def test_compare_toy_file(tmp_path):
    path = tmp_path / "toy.h5"
    _toy(path)
    comp = compare(scan_file(path))
    by = {(c["group"], c["column"]): c for c in comp["columns"]}
    assert by[("DoubleCompactObjects", "Mass(1)")]["std_col"] == "mass1_dco"
    assert by[("DoubleCompactObjects", "Mass(1)")]["match"] == "alias"
    assert by[("DoubleCompactObjects", "Mass(1)")]["check"] == "ok"
    assert by[("DoubleCompactObjects", "Mass2")]["match"] == "suggested"
    assert by[("DoubleCompactObjects", "Mass2")]["std_col"] == "mass2_dco"
    assert by[("DoubleCompactObjects", "My_Custom_Column")]["match"] == "extra"
    assert by[("BSE_Pulsar_Evolution", "SEED")]["match"] == ""
    assert ("systems", "mass1_zams", "whole group missing") in comp["missing"]
    assert by[("DoubleCompactObjects", "Stellar_Type(1)")]["stats"]["values"] == "13: 1; 14: 3"


def test_cli_writes_both_files(tmp_path):
    a, b = tmp_path / "a.h5", tmp_path / "b.h5"
    _toy(a)
    _toy(b, extra_column="Eccentricity@DCO")
    main([str(a), str(b), "--dataset", "toy-2026-test", "--out", str(tmp_path / "out")])
    rows = list(csv.DictReader(open(tmp_path / "out" / "data_headers.csv")))
    assert {r["file"] for r in rows} == {"a.h5", "b.h5"}   # same folder: labels are the file names
    md = (tmp_path / "out" / "column_mapping.md").read_text()
    for section in ["## Summary", "## Possible matches (to do)", "## Standard columns missing",
                    "## Columns not in the standard list (to do)", "## Differences between the files",
                    "## About this file (to do)"]:
        assert section in md
    assert "- [ ] `DoubleCompactObjects/Mass2`" in md
    assert "take the number from the paper" in md


@pytest.mark.skipif(not TUTORIAL_FILE.exists(), reason="tutorial file not available")
def test_tutorial_file_matches_the_standard_list():
    comp = compare(scan_file(TUTORIAL_FILE, quick=True))
    assert {c["match"] for c in comp["columns"]} <= {"alias", "standard"}
    from growl_tools.standard_columns import STANDARD_COLUMNS
    tier1_missing = {(g, c) for g, c, _ in comp["missing"] if STANDARD_COLUMNS[g][c]["tier"] == 1}
    assert tier1_missing == {("systems", "semi_major_axis_zams"), ("systems", "eccentricity_zams"),
                             ("double_compact_objects", "semi_major_axis_dco"),
                             ("double_compact_objects", "eccentricity_dco")}
    assert comp["copied"] == []          # the tutorial file has both columns in its DCO table
    assert comp["computed"] == [("double_compact_objects", "delay_time")]


def test_metallicity_and_weight_copied_from_systems(tmp_path):
    path = tmp_path / "toy.h5"
    with h5py.File(path, "w") as f:
        s = f.create_group("BSE_System_Parameters")
        s["SEED"] = np.arange(4, dtype="uint64")
        s["Metallicity@ZAMS(1)"] = np.full(4, 1e-3)
        s["mixture_weight"] = np.ones(4)
        d = f.create_group("BSE_Double_Compact_Objects")
        d["SEED"] = np.array([1, 3], dtype="uint64")
        d["Mass(1)"] = np.array([10.0, 20.0])
    comp = compare(scan_file(path))
    assert set(comp["copied"]) == {"metallicity_zams", "weight"}
    missing_dco = {c for g, c, _ in comp["missing"] if g == "double_compact_objects"}
    assert "metallicity_zams" not in missing_dco and "weight" not in missing_dco


def test_missing_rates_group_is_not_a_problem(tmp_path):
    path = tmp_path / "toy.h5"
    _toy(path)
    comp = compare(scan_file(path))
    assert "rates" in comp["absent_optional"]
    assert not any(g == "rates" for g, _, _ in comp["missing"])


def test_legacy_column_vectors_and_settings_group(tmp_path):
    path = tmp_path / "legacy.h5"
    with h5py.File(path, "w") as f:
        d = f.create_group("doubleCompactObjects")             # legacy COMPAS group name
        d["seed"] = np.arange(3).reshape(3, 1)                  # legacy files store (N, 1) arrays
        d["M1"] = np.array([[3.0], [5.0], [7.0]])
        f.create_group("Run_Details")["COMPAS-Version"] = np.array([b"02.34.06"])
    scan = scan_file(path)
    assert scan["groups"]["doubleCompactObjects"]["columns"]["M1"]["max"] == "7"
    comp = compare(scan)
    assert comp["groups"]["double_compact_objects"][0] == "doubleCompactObjects"
    assert not any(c["group"] == "Run_Details" for c in comp["columns"])


def test_legacy_birth_values_in_dco_table(tmp_path):
    path = tmp_path / "legacy.h5"
    with h5py.File(path, "w") as f:
        d = f.create_group("doubleCompactObjects")
        d["seed"] = np.arange(2).reshape(2, 1)
        d["M1ZAMS"] = np.array([[20.0], [30.0]])
        d["separationInitial"] = np.array([[1.0], [2.0]])
        d["tc"] = np.array([[10.0], [20.0]])
    by = {c["column"]: c for c in compare(scan_file(path))["columns"]}
    assert (by["M1ZAMS"]["std_group"], by["M1ZAMS"]["std_col"]) == ("systems", "mass1_zams")
    assert by["separationInitial"]["std_col"] == "semi_major_axis_zams"
    assert (by["tc"]["std_col"], by["tc"]["unit"]) == ("coalescence_time", "Myr")


def test_units_attribute_and_ce_summary(tmp_path):
    path = tmp_path / "v03.h5"
    with h5py.File(path, "w") as f:
        d = f.create_group("BSE_Double_Compact_Objects")
        d["SEED"] = np.array([1, 2], dtype="uint64")
        d["SemiMajorAxis@DCO"] = np.array([0.1, 0.2])
        d["SemiMajorAxis@DCO"].attrs["units"] = np.bytes_(b"Rsol")      # file states another unit
        ce = f.create_group("BSE_Common_Envelopes")
        ce["SEED"] = np.array([1, 1], dtype="uint64")
        ce["Optimistic_CE"] = np.array([0, 1], dtype="uint8")
        ce["Immediate_RLOF>CE"] = np.array([0, 0], dtype="uint8")
    comp = compare(scan_file(path))
    by = {c["column"]: c for c in comp["columns"] if c["group"] == "BSE_Double_Compact_Objects"}
    assert by["SemiMajorAxis@DCO"]["unit"] == "Rsun"
    assert {c for g, c in comp["computed"]} >= {"n_common_envelopes", "optimistic_ce",
                                                 "immediate_rlof_after_ce"}
    assert "supernovae" in comp["absent_optional"]


def test_submodel_files_with_the_same_name(tmp_path):
    for sub, extra in [("modelA", "My_Custom_Column"), ("modelB", "Another_Column")]:
        (tmp_path / sub).mkdir()
        _toy(tmp_path / sub / "COMPAS_Output.h5", extra_column=extra)
    main([str(tmp_path / "modelA" / "COMPAS_Output.h5"), str(tmp_path / "modelB" / "COMPAS_Output.h5"),
          "--dataset", "toy-2026-test", "--out", str(tmp_path / "out")])
    rows = list(csv.DictReader(open(tmp_path / "out" / "data_headers.csv")))
    assert {r["file"] for r in rows} == {"modelA/COMPAS_Output.h5", "modelB/COMPAS_Output.h5"}
    md = (tmp_path / "out" / "column_mapping.md").read_text()
    assert "present in `modelB/COMPAS_Output.h5`: `DoubleCompactObjects/Another_Column`" in md
