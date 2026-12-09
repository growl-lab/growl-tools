import numpy as np
import pytest

from growl_tools.cosmic_integration import SFH_PRESETS, dP_dlnZ, madau_dickinson_sfrd, sspc_sfr_info
from growl_tools.formation_efficiency import dco_type


def test_metallicity_distribution_is_normalised():
    lnZ = np.linspace(np.log(1e-8), np.log(10.0), 20001)

    for preset in SFH_PRESETS.values():
        P = dP_dlnZ(lnZ, [0.0, 2.0, 6.0], **preset["metallicity"])

        assert np.trapezoid(P, lnZ, axis=1) == pytest.approx(1.0, abs=1e-3)


def test_sfrd_peaks_near_cosmic_noon():
    z = np.linspace(0, 8, 801)
    psi = madau_dickinson_sfrd(z, **SFH_PRESETS["vanson2023"]["sfrd"])

    assert 1.5 < z[np.argmax(psi)] < 3.0


def test_sfr_info_uses_the_given_metallicity_bins():
    pytest.importorskip("astropy")
    edges = np.logspace(-4, np.log10(0.03), 11)
    info = sspc_sfr_info(edges)

    assert np.array_equal(info["metallicity_bin_edges"], edges)
    assert info["metallicity_distribution_array"].shape == (200, 10)


def test_dco_type():
    assert list(dco_type([14, 14, 13, 13, 12], [14, 13, 14, 13, 14])) == ["BBH", "BHNS", "BHNS", "BNS", ""]
