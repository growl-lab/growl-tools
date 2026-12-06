import json
from pathlib import Path

import h5py
import numpy as np

__all__ = (
    "read_growl_metadata",
    "v03_toy",
)


def read_growl_metadata(path: Path):
    """
    Return metadata from a GROWL file path.
    """

    with h5py.File(path, "r") as file:
        growl_data = file["growl"]

    return (
        json.loads(growl_data.attrs["metadata"]),
        growl_data["metallicity_bin_edges"][()],
        growl_data["n_systems_per_bin"][()],
    )


# TODO: Convert this utility to a proper fixture
def v03_toy(path):
    """
    A small file shaped like default COMPAS v03 output.
    """

    with h5py.File(path, "w") as f:
        s = f.create_group("BSE_System_Parameters")
        s["SEED"] = np.array([1, 2, 3], dtype="uint64")
        s["Metallicity@ZAMS(1)"] = np.array([1e-3, 2e-3, 3e-3])
        s["Mass@ZAMS(1)"] = np.array([20.0, 30.0, 40.0])

        d = f.create_group("BSE_Double_Compact_Objects")
        d["SEED"] = np.array([3, 1], dtype="uint64")
        d["Time"] = np.array([5.0, 6.0])
        d["Coalescence_Time"] = np.array([100.0, 200.0])
        d["My_Custom_Column"] = np.array([7.0, 8.0])  # not in the standard list

        ce = f.create_group("BSE_Common_Envelopes")
        ce["SEED"] = np.array([1, 1, 2], dtype="uint64")
        ce["Optimistic_CE"] = np.array([0, 1, 0], dtype="uint8")
        ce["Immediate_RLOF>CE"] = np.array([0, 0, 0], dtype="uint8")
        ce["SemiMajorAxis<CE"] = np.array([215.032, 430.064, 21.5032])
        ce["SemiMajorAxis<CE"].attrs["units"] = np.bytes_(b"Rsol")  # converted to AU

        f.create_group("Run_Details")["COMPAS-Version"] = np.array([b"03.29.02"])
