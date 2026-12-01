import h5py
import numpy as np
import pytest

from growl_tools.standardize import main, parse_confirmed_matches, standardize_file


def _v03_toy(path):
    """A small file shaped like default COMPAS v03 output."""
    with h5py.File(path, "w") as f:
        s = f.create_group("BSE_System_Parameters")
        s["SEED"] = np.array([1, 2, 3], dtype="uint64")
        s["Metallicity@ZAMS(1)"] = np.array([1e-3, 2e-3, 3e-3])
        s["Mass@ZAMS(1)"] = np.array([20.0, 30.0, 40.0])
        d = f.create_group("BSE_Double_Compact_Objects")
        d["SEED"] = np.array([3, 1], dtype="uint64")
        d["Time"] = np.array([5.0, 6.0])
        d["Coalescence_Time"] = np.array([100.0, 200.0])
        d["My_Custom_Column"] = np.array([7.0, 8.0])                 # not in the standard list
        ce = f.create_group("BSE_Common_Envelopes")
        ce["SEED"] = np.array([1, 1, 2], dtype="uint64")
        ce["Optimistic_CE"] = np.array([0, 1, 0], dtype="uint8")
        ce["Immediate_RLOF>CE"] = np.array([0, 0, 0], dtype="uint8")
        ce["SemiMajorAxis<CE"] = np.array([215.032, 430.064, 21.5032])
        ce["SemiMajorAxis<CE"].attrs["units"] = np.bytes_(b"Rsol")    # converted to AU
        f.create_group("Run_Details")["COMPAS-Version"] = np.array([b"03.29.02"])


def test_standardize_toy(tmp_path):
    (tmp_path / "fiducial").mkdir()
    src = tmp_path / "fiducial" / "COMPAS_Output.h5"
    _v03_toy(src)
    r = standardize_file(str(src), "toy-2026-test", "fiducial")
    assert not r["problems"]
    with h5py.File(r["out_path"]) as f:
        assert f.attrs["dataset"] == "toy-2026-test" and f.attrs["submodel"] == "fiducial"
        d = f["double_compact_objects"]
        assert list(d["delay_time"][()]) == [105.0, 206.0]
        assert list(d["metallicity_zams"][()]) == [3e-3, 1e-3]          # copied by seed
        assert list(d["n_common_envelopes"][()]) == [0, 2]
        assert list(d["optimistic_ce"][()]) == [0, 1]
        a = f["common_envelopes/semi_major_axis_before_ce"]
        assert a.attrs["unit"] == "AU" and a.attrs["original_unit"] == "Rsun"
        assert a[0] == pytest.approx(1.0, rel=1e-4)
        assert list(f["extra/BSE_Double_Compact_Objects/My_Custom_Column"][()]) == [7.0, 8.0]
        assert f["run_details/COMPAS-Version"][0] == b"03.29.02"
        assert f["systems/mass1_zams"].attrs["original_name"] == "Mass@ZAMS(1)"
    with pytest.raises(FileExistsError):
        standardize_file(str(src), "toy-2026-test", "fiducial")


def test_legacy_column_vectors(tmp_path):
    src = tmp_path / "legacy.h5"
    with h5py.File(src, "w") as f:
        d = f.create_group("doubleCompactObjects")
        d["seed"] = np.arange(3).reshape(3, 1)
        d["tc"] = np.array([[1.0], [2.0], [3.0]])
        d["tform"] = np.array([[10.0], [20.0], [30.0]])
        d["M1ZAMS"] = np.array([[20.0], [25.0], [30.0]])               # birth value in DCO table
    r = standardize_file(str(src), "legacy-test", "fiducial", out_path=str(tmp_path / "out.h5"))
    assert not r["problems"]
    with h5py.File(tmp_path / "out.h5") as f:
        d = f["double_compact_objects"]
        assert d["coalescence_time"].shape == (3,)
        assert list(d["delay_time"][()]) == [11.0, 22.0, 33.0]
        assert list(d["mass1_zams"][()]) == [20.0, 25.0, 30.0]


def test_confirmed_match_from_column_mapping(tmp_path):
    src = tmp_path / "f.h5"
    with h5py.File(src, "w") as f:
        d = f.create_group("BSE_Double_Compact_Objects")
        d["SEED"] = np.arange(2, dtype="uint64")
        d["Mass2"] = np.array([4.0, 8.0])
    md = tmp_path / "column_mapping.md"
    md.write_text("- [x] `BSE_Double_Compact_Objects/Mass2` (values 4 to 8) is "
                  "`double_compact_objects/mass2_dco` (Mass of ...; standard unit: Msun). "
                  "Unit in the file: Msun\n")
    confirmed = parse_confirmed_matches(str(md))
    assert confirmed[("BSE_Double_Compact_Objects", "Mass2")][:2] == ("double_compact_objects", "mass2_dco")
    main([str(src), "--dataset", "toy-2026-test", "--mapping", str(md), "--report", str(tmp_path)])
    with h5py.File(tmp_path / "growl_standard.h5") as f:
        assert list(f["double_compact_objects/mass2_dco"][()]) == [4.0, 8.0]
    assert "Matches confirmed in `column_mapping.md`" in (tmp_path / "standardization_report.md").read_text()


def test_formation_efficiency_from_standard_file(tmp_path):
    from growl_tools.formation_efficiency import SamplingSetup, compute_formation_efficiencies
    src = tmp_path / "f.h5"
    rng = np.random.default_rng(1)
    n = 1000
    with h5py.File(src, "w") as f:
        s = f.create_group("BSE_System_Parameters")
        s["SEED"] = np.arange(n, dtype="uint64")
        s["Metallicity@ZAMS(1)"] = 10 ** rng.uniform(-4, np.log10(0.03), n)
        d = f.create_group("BSE_Double_Compact_Objects")
        d["SEED"] = np.arange(10, dtype="uint64")
        d["Stellar_Type(1)"] = np.full(10, 14, dtype="int32")
        d["Stellar_Type(2)"] = np.full(10, 14, dtype="int32")
        d["Merges_Hubble_Time"] = np.array([1] * 8 + [0] * 2, dtype="uint8")
        d["Time"] = np.ones(10)
        d["Coalescence_Time"] = np.ones(10)
    standardize_file(str(src), "toy-2026-test", "fiducial", out_path=str(tmp_path / "std.h5"))
    fe = compute_formation_efficiencies(str(tmp_path / "std.h5"), SamplingSetup(m1_min=5, m1_max=150))
    assert fe["n_used_is"] == "actual"                     # unweighted: the actual counts
    assert len(fe["dco"]) == 8                             # merging only
    assert fe["mean"]["BBH"] == pytest.approx(8 / (n * fe["m_rep"]))
