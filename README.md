# growl-tools

Python tools for the [GROWL catalog](https://github.com/growl-lab/growl-catalog): converting population-synthesis output to the GROWL standard HDF5 format, computing formation efficiencies, and cosmic integration.

## Install

> [!IMPORTANT]  
> Requires Python 3.10–3.14. Python 3.15 is not supported at the moment.
> `h5py` does not publish wheels for 3.15 yet: https://github.com/h5py/h5py/issues/2993

## Install with pip

Create and activate a virtual environment with a supported Python version, then install:

    python3.14 -m venv .venv
    source .venv/bin/activate
    pip install git+https://github.com/growl-lab/growl-tools.git

For development:

    git clone https://github.com/growl-lab/growl-tools.git
    cd growl-tools
    python3.14 -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    pytest

## Install with uv

Create and activate a virtual environment with a supported Python version, then install:

    uv venv --python 3.14
    source .venv/bin/activate
    uv pip install git+https://github.com/growl-lab/growl-tools.git

If an existing environment was created with Python 3.15, recreate it:

    uv venv --clear --python 3.14

Or add it as a dependency to an existing uv-managed project:

    uv add "git+https://github.com/growl-lab/growl-tools.git"

For development:

    git clone https://github.com/growl-lab/growl-tools.git
    cd growl-tools
    uv sync
    uv run pytest

## Citing

Citation information will be added with the first Zenodo release. See `CITATION.cff`.
