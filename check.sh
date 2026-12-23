#!/bin/sh
# runs every test: draws, layout check, table, renderer
cd "$(dirname "$0")" && exec uv run --no-project --with mido==1.3.3 --with 'numpy>=1.26' --with soundfile==0.14.0 python -B -W ignore::ResourceWarning -m unittest discover -s tests "$@"
