import json

import h5py

__all__ = ("read_growl_metadata",)


def read_growl_metadata(path):
    """Return (metadata dict, metallicity_bin_edges, n_systems_per_bin) of a GROWL file."""
    with h5py.File(path, "r") as f:
        g = f["growl"]
        return (json.loads(g.attrs["metadata"]), g["metallicity_bin_edges"][()], g["n_systems_per_bin"][()])
