import csv
from pathlib import Path

import h5py
import numpy as np
import pytest

from growl_tools.check_columns import compare, main, scan_file

TUTORIAL_FILE = Path("~/Projects/GitHub/GROWL-catalog-public/onboarding_growl/data/"
                     "vanSon2022_data/COMPAS_Output_wWeights.h5").expanduser()


def _toy(path, extra_column="SemiMajorAxis@DCO"):
    with h5py.File(path, "w") as f:
        dco = f.create_group("DoubleCompactObjects")            # older COMPAS group name
        dco["SEED"] = np.arange(4, dtype="uint64")
        dco["Mass(1)"] = np.array([5.0, 10.0, 20.0, 30.0])      # known alias
        dco["Mass2"] = np.array([4.0, 8.0, 15.0, 25.0])         # new name for Mass(2)
        dco["Stellar_Type(1)"] = np.array([14, 14, 13, 14], dtype="int32")
        dco[extra_column] = np.ones(4)                          # not in the standard list
        f.create_group("BSE_Supernovae")["SEED"] = np.arange(2)  # group not in the standard list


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
    assert by[("DoubleCompactObjects", "SemiMajorAxis@DCO")]["match"] == "extra"
    assert by[("BSE_Supernovae", "SEED")]["match"] == ""
    assert ("systems", "mass1_zams", "whole group missing") in comp["missing"]
    assert by[("DoubleCompactObjects", "Stellar_Type(1)")]["stats"]["values"] == "13: 1; 14: 3"


def test_cli_writes_both_files(tmp_path):
    a, b = tmp_path / "a.h5", tmp_path / "b.h5"
    _toy(a)
    _toy(b, extra_column="Eccentricity@DCO")
    main([str(a), str(b), "--dataset", "toy-2026-test", "--out", str(tmp_path / "out")])
    rows = list(csv.DictReader(open(tmp_path / "out" / "data_headers.csv")))
    assert {r["file"] for r in rows} == {"a.h5", "b.h5"}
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
    assert [(g, c) for g, c, _ in comp["missing"]] == [("systems", "semi_major_axis_zams")]
