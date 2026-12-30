#!/bin/bash
# OpenRAM environment for the IHP SG13G2 port:   source setup_ihp.sh
# Paths are derived from this script's location. The PDK is IHP_PDK_ROOT if set,
# otherwise PDK_ROOT, otherwise ~/IHP-Open-PDK (as everywhere else in the port).

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

export OPENRAM_HOME="$REPO_ROOT/compiler"
export OPENRAM_TECH="$REPO_ROOT/technology"
export IHP_PDK_ROOT="${IHP_PDK_ROOT:-${PDK_ROOT:-$HOME/IHP-Open-PDK}}"
export PYTHONPATH="$OPENRAM_HOME${PYTHONPATH:+:$PYTHONPATH}"

if [ ! -d "$IHP_PDK_ROOT/ihp-sg13g2" ]; then
    echo "ERROR: IHP-Open-PDK not found at $IHP_PDK_ROOT (no ihp-sg13g2/ inside)"
    echo "  export IHP_PDK_ROOT=/path/to/IHP-Open-PDK   (https://github.com/IHP-GmbH/IHP-Open-PDK)"
fi
# The PDK's DRC/LVS wrappers (run_drc.py / run_lvs.py) run under `python3` and import the
# `klayout` Python module; the macro build calls them through PATH.
if ! python3 -c 'import klayout' >/dev/null 2>&1; then
    echo "WARNING: python3 has no 'klayout' module: in-build DRC/LVS will fail"
    echo "  (pip install klayout, or put a python3 that has it first on PATH)"
fi

echo "OpenRAM (IHP) environment: OPENRAM_HOME=$OPENRAM_HOME"
echo "                           OPENRAM_TECH=$OPENRAM_TECH"
echo "                           IHP_PDK_ROOT=$IHP_PDK_ROOT"
