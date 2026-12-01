# growl-tools

Python tools for the [GROWL catalog](https://github.com/growl-lab/growl-catalog): converting population-synthesis output to the GROWL standard HDF5 format, computing formation efficiencies, and cosmic integration.

## Install

    pip install git+https://github.com/growl-lab/growl-tools.git

For development:

    git clone https://github.com/growl-lab/growl-tools.git
    cd growl-tools
    pip install -e ".[test]"
    pytest

## Checking a data file against the GROWL standard columns

    growl-check-columns <file>.h5 [<file2>.h5 ...] --dataset <dataset-name> --out <folder>

writes `data_headers.csv` (every group and column, with statistics and the standard column it
maps to) and `column_mapping.md` (a checklist to complete). The standard columns are listed in
[`docs/standard_columns.md`](docs/standard_columns.md); an example of the output for the
onboarding tutorial file is in [`docs/example_vanson-2023-sfrd/`](docs/example_vanson-2023-sfrd/).

## Citing

Citation information will be added with the first Zenodo release. See `CITATION.cff`.
