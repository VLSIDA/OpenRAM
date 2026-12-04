#!/usr/bin/env bash
# SPICE-simulate a generated IHP SRAM macro with ngspice:
#   1. functional simulation (random reads/writes checked against a model)  sram_func.py
#   2. full timing/power characterization -> Liberty .lib                   sram_char.py
#
# Usage:  macros/sim_ihp.sh [macro=small_config_ihp] [cycles=50] [period_ns=10]
# Long runs: nohup macros/sim_ihp.sh > sim_ihp.log 2>&1 &
# SIM_THREADS=<n> sets ngspice threads (default 3). -n: no DRC/LVS tools needed.
#
# Needs python3 (numpy, scipy, scikit-learn) and ngspice; if they are missing it re-runs
# itself inside the repository's `nix develop` shell. The PDK is found as everywhere
# else for ihp (IHP_PDK_ROOT -> PDK_ROOT -> ~/IHP-Open-PDK).
# Results go to macros/<macro>/sim/; simulator scratch files are kept (-k) in
# the /tmp/openram_* directory named in each log.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/.." && pwd)"

if ! { python3 -c 'import numpy, scipy, sklearn' && command -v ngspice; } >/dev/null 2>&1; then
    if [ -z "${SIM_IHP_IN_NIX:-}" ] && command -v nix >/dev/null 2>&1; then
        echo "python3 deps or ngspice missing; entering 'nix develop' ($repo/flake.nix)"
        SIM_IHP_IN_NIX=1 exec nix --extra-experimental-features 'nix-command flakes' \
            develop "$repo" -c "$0" "$@"
    fi
    echo "ERROR: need python3 with numpy/scipy/scikit-learn and ngspice (or nix)." >&2
    exit 1
fi

macro="${1:-small_config_ihp}"
cycles="${2:-50}"
period="${3:-10}"
threads="${SIM_THREADS:-3}"   # ngspice threads per simulation

export OPENRAM_HOME="$repo/compiler" OPENRAM_TECH="$repo/technology"
export PYTHONPATH="$OPENRAM_HOME${PYTHONPATH:+:$PYTHONPATH}"
config="$here/sram_configs/$macro.py"
netlist="$here/$macro/$macro.sp"
out="$here/$macro/sim"
for f in "$config" "$netlist"; do
    [ -f "$f" ] || { echo "ERROR: $f not found (build the macro first)." >&2; exit 1; }
done
mkdir -p "$out"

echo "== $(date '+%F %T') $macro: functional simulation, $cycles cycles @ $period ns"
python3 "$repo/sram_func.py" -v -k -n -m "$threads" -o "$macro" -p "$out" \
    "$config" "$netlist" "$cycles" "$period" 2>&1 | tee "$out/functional.log" || true

echo "== $(date '+%F %T') $macro: characterization"
python3 "$repo/sram_char.py" -v -k -n -m "$threads" -o "$macro" -p "$out" \
    "$config" "$netlist" 2>&1 | tee "$out/characterization.log" || true

echo "== $(date '+%F %T') done"
status=0
if grep -q '^FAILED' "$out/functional.log"; then
    echo "FUNCTIONAL: FAILED ($(grep -m1 '^FAILED' "$out/functional.log"))"; status=1
else
    echo "FUNCTIONAL: passed"
fi
if ls "$out"/*.lib >/dev/null 2>&1; then
    echo "CHARACTERIZATION: $(ls "$out"/*.lib)"
else
    echo "CHARACTERIZATION: no .lib produced (see $out/characterization.log)"; status=1
fi
exit $status
