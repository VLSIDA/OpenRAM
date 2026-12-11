#!/usr/bin/env bash
# Netlist a cell's schematic, then run the IHP PDK DRC (main + sg13g2_maximal decks, no
# density; same options as OpenRAM's macro DRC) on its layout <cell>/klayout/<cell>.gds and
# LVS of the layout against the schematic's netlist.
#
#   ./check.sh <cell>            e.g. ./check.sh sense_amp
#
# Needs xschem and klayout on PATH and a python3 with the `klayout` module
# (pip install klayout) for the PDK wrappers; set PYTHON=/path/to/python3 to choose one.
# PDK: IHP_PDK_ROOT -> PDK_ROOT -> ~/IHP-Open-PDK. Run directories: <cell>/klayout/{drc,lvs}_<cell>/.
set -euo pipefail
cell="${1:?usage: $0 <cell>}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
pdk="${IHP_PDK_ROOT:-${PDK_ROOT:-$HOME/IHP-Open-PDK}}"
tech="$pdk/ihp-sg13g2/libs.tech/klayout/tech"
py="${PYTHON:-python3}"
xdir="$here/$cell/xschem"
kdir="$here/$cell/klayout"
gds="$kdir/$cell.gds"
cdl="$xdir/$cell.lvs.spice"

# <cell>.sch -> <cell>.lvs.spice (M devices: LVS, lvs_lib/) and <cell>.spice (X devices, the
# PDK models are subcircuits: ngspice, sp_lib/). The .subckt port order is the pin order of
# <cell>.sym, which is the order OpenRAM connects the cell in: keep it when editing the symbol.
tmp="$(mktemp -d)"
PDK_ROOT="$pdk" PDK=ihp-sg13g2 xschem --rcfile "$pdk/ihp-sg13g2/libs.tech/xschem/xschemrc" \
    -q -x -n -s -o "$tmp" --tcl "set lvs_netlist 1" "$xdir/$cell.sch" >/dev/null 2>&1 || true
[ -s "$tmp/$cell.spice" ] || { echo "SCH $cell: xschem could not netlist $cell.sch"; exit 1; }
# xschem writes "M" + instance name (MP5 -> MMP5) and m=1 on every device
body() { awk '/^\.subckt/,/^\.ends/' "$tmp/$cell.spice" | grep -v '^\*' | sed -e 's/ m=1$//'; }
{ echo "* $cell (LVS netlist, M devices) -- netlisted from $cell.sch by check.sh"
  body | sed -e 's/^M//'; } > "$cdl"
{ echo "* $cell (simulation netlist, X devices) -- netlisted from $cell.sch by check.sh"
  body | sed -e 's/^M/X/'; } > "$xdir/$cell.spice"
rm -rf "$tmp"
echo "SCH $cell: $(grep -c '^M' "$cdl") devices, ports $(grep '^\.subckt' "$cdl" | cut -d' ' -f3-)"

rm -rf "$kdir/drc_$cell" "$kdir/drc_${cell}_array" "$kdir/lvs_$cell"
ndrc=0
drc() {     # drc <gds> <topcell> <run_dir>: PDK DRC, adds the violation count to ndrc
"$py" "$tech/drc/run_drc.py" --path="$1" --topcell="$2" --run_dir="$3" \
    --run_mode=deep --mp=1 --no_density \
    --drc_json="$pdk/ihp-sg13g2/libs.tech/klayout/python/sg13g2_pycell_lib/sg13g2_tech_mod.json" \
    >/dev/null 2>&1 || true   # same settings as OpenRAM's macro DRC
for db in "$3"/*_full.lyrdb; do
    n=$(grep -c '<item>' "$db" || true); ndrc=$((ndrc + n))
    [ "$n" -gt 0 ] && "$py" - "$db" <<'EOF'
import sys, re, collections
s = open(sys.argv[1]).read()
c = collections.Counter(re.findall(r"<item>\s*<tags\s*/>\s*<category>'?([^<']+?)'?</category>", s))
for k, v in sorted(c.items()):
    print("   DRC %-14s %d" % (k, v))
EOF
done
return 0
}
drc "$gds" "$cell" "$kdir/drc_$cell"
# <cell>_array.gds: a few cells placed as OpenRAM places them (mirrored bitcell rows, decoder
# rows, dff rows with the via landings dff_array adds), for the rules between neighbours.
# Its sub-cells are replaced by the current <name>/klayout/<name>.gds before the check, so
# only the arrangement is stored there.
if [ -f "$kdir/${cell}_array.gds" ]; then
    mkdir -p "$kdir/drc_${cell}_array"; arr="$kdir/drc_${cell}_array/${cell}_array.gds"
    "$py" - "$kdir/${cell}_array.gds" "$here" "$arr" <<'EOF'
import sys, klayout.db as db
src, here, out = sys.argv[1:]
a = db.Layout(); a.read(src)
top = a.top_cell()
ly = db.Layout(); ly.dbu = a.dbu
names = {a.cell(i.cell_index).name for i in top.each_inst()}
for n in sorted(names):
    ly.read("%s/%s/klayout/%s.gds" % (here, n, n))
new = ly.create_cell(top.name)
for li in a.layer_indexes():
    new.shapes(ly.layer(a.get_info(li))).insert(top.shapes(li))
for inst in top.each_inst():
    ia = inst.cell_inst
    ia.cell_index = ly.cell_by_name(a.cell(inst.cell_index).name)
    new.insert(ia)
ly.write(out)
EOF
    drc "$arr" "${cell}_array" "$kdir/drc_${cell}_array"
fi
echo "DRC $cell: $ndrc violation(s)"

"$py" "$tech/lvs/run_lvs.py" --layout="$gds" --netlist="$cdl" --topcell="$cell" \
    --run_dir="$kdir/lvs_$cell" --run_mode=flat >"$kdir/lvs.log" 2>&1 || true
if grep -q "Congratulations" "$kdir/lvs.log"; then
    echo "LVS $cell: match"
else
    echo "LVS $cell: MISMATCH (see $kdir/lvs.log, $kdir/lvs_$cell/)"; exit 1
fi
