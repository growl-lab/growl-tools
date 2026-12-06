import json
from pathlib import Path

import h5py

__all__ = ("read_growl_metadata",)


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
