# IHP SG13G2 library cells (sources)

The cells OpenRAM reads from `technology/ihp/{gds_lib,lvs_lib,sp_lib}` are exported from
here (formerly `layouts_by_michael/` in the openram_ma thesis repository). There is no
`tri_gate`: OpenRAM uses it only in the multi-bank code, which no SRAM instantiates.

Replacements for the thesis' hand-drawn cells (Chethan Ravish): `sense_amp` and
`write_driver` (re-sized, see below), and -- re-drawn denser, same devices -- the bitcell
trio `cell_1rw` / `dummy_cell_1rw` / `replica_cell_1rw`, the decoder cells `inv_dec` /
`nand2_dec` / `nand3_dec` and the flop `dff`. They were first drawn by scripts; the
schematics and layouts are now edited directly in xschem and KLayout, and LVS keeps the
two together:

```
<cell>/xschem/<cell>.sch     schematic (xschem, IHP sg13g2_pr symbols)
<cell>/xschem/<cell>.sym     symbol; its pin order is the .subckt port order OpenRAM uses
   -> check.sh               -> <cell>.lvs.spice (M devices), <cell>.spice (X devices)
<cell>/klayout/<cell>.gds    layout (KLayout; transistors are PDK SG13_dev PCells)
<cell>/klayout/<cell>_array.gds  a few instances placed as OpenRAM places them (where the
                             cell shares rails, taps or contacts with its neighbours)
check.sh <cell>              netlist the schematic, PDK DRC of the cell and its array, LVS
lib/export_openram.py        cell -> gds_lib/, lvs_lib/, sp_lib/ (see Integration)
sim/run.sh                   testbenches: new vs original cells -> sim/results.txt
```

The array files store only the arrangement: `check.sh` replaces their sub-cells with the
current `<name>/klayout/<name>.gds` before the DRC, so an edited cell is checked against
its neighbours without touching the array file.

The schematics are drawn like the layouts: devices in the cell's rows and left-to-right
order (the rows above the vdd rail upside down, as they sit in the cell), one straight
gate line per P/N pair, rails as wires, and wires wherever a net can be drawn without
clutter; labels only for long-distance nets (e.g. q/qb to the sense amp's output stage)
and bulk ties that would otherwise cross. Wires that only cross do not connect in xschem;
a junction needs a wire end on the other wire. Name every internal net (`lab_wire`):
xschem's automatic names (`net1`, `net2`, ...) collide with the dff's own net names.

`check.sh` needs `xschem`, `klayout` and a `python3` with the `klayout` module
(`pip install klayout`; pick one with `PYTHON=...`) for the PDK DRC/LVS wrappers.
`sim/run.sh` needs `ngspice`. The PDK is found as in the rest of the repo
(`IHP_PDK_ROOT` -> `PDK_ROOT` -> `~/IHP-Open-PDK`); nothing machine-specific is written to
tracked files.

Status: every cell DRC clean (PDK main + maximal decks; bitcells also as a mirrored 3x3
array, decoder cells in mirrored and2/and3-style rows, sense_amp / write_driver three
abutted at the 3.11 um column pitch, dff in a mirrored 3x2 and a single 3x1 row with the
via landings dff_array adds) and LVS clean.

| cell | before | now |
|---|---|---|
| cell_1rw (+ dummy, replica) | 4.28 x 5.635 um | 3.11 x 2.54 um (7.9 um2): one NMOS diffusion (access + pull-down in series), taps under the rails, rows mirrored (`mirror.x = True`) and sharing rails |
| inv_dec / nand2_dec / nand3_dec | 2.6 / 3.2 / 2.9 x 5.635 um, horizontal gates | 1.89 / 2.44 / 4.48 x 2.54 um, vertical gates; nand3's 0.9 series stack folded into two parallel 0.45 stacks |
| sense_amp | 4.28 x 10.92 um | 3.11 x 11.06 um |
| write_driver | 4.28 x 9.25 um | 3.11 x 10.86 um (din inverter now 0.5/1.0, one diffusion with the bl buffer) |
| dff | 19.07 x 5.635 um, Metal1 only | 5.10 x 7.56 um, same 26 devices: two stacked P/N rows, Metal2 between them; D / Q / clk on Metal2 as upstream expects (small_config_ihp 302 x 125 -> 113 x 141 um) |

Integration: with all eight cells exported, `small_config_ihp` is DRC 0, LVS clean and
passes the flat supply check. Input pins sit >= 0.40 um
apart and inv_dec's Z is a 0.29 um-high pad, so OpenRAM's 0.29 x 0.21 um via landings clear
their neighbours (see Layout notes, decoder cells). The write_driver schematic drawing still
shows an older floorplan (netlist current, LVS clean).

## What was wrong, what changed

### write_driver

| | original | new |
|---|---|---|
| data polarity | din=1 pulls **bl** low: the cell (q on the bl side) stores 0, the sense amp then reads 0 -- the data path was inverted | din=1 pulls **br** low |
| bitline pull-down | 0.6 um | 1.5 um |
| NAND2 (en, din / dinb) | all devices 0.3 um: series NMOS half as strong as the PMOS | series NMOS 0.6, PMOS 0.6 (2x / 1x a 0.3/0.6 unit inverter) |
| buffers to the pull-downs | 0.3 / 0.6 | 0.5 / 1.0 |
| din inverter | 0.3 / 0.6 | 0.6 / 0.6 (shares the NAND's PMOS diffusion) |

Topology is otherwise Chethan's (pull-down only; the other bitline keeps its precharge).

### sense_amp

The original is not a latch (the README called it "latch-based"): it is a static
current-mirror differential amplifier with minimum-size inputs (0.3/0.13 um) followed by
an inverter. It draws ~66 uA per column for as long as `en` is high, has a systematic
offset (the inverter threshold does not sit at the amplifier's balance point) and its
speed depends on the bitline split. The input pair was also placed at different heights.

It is replaced by OpenRAM's reference **latch-type** sense amplifier (the topology of the
upstream scn4m_subm/freepdk45 cells, which the replica-bitline timing in the control logic
is designed around): PMOS isolation devices pass bl/br onto the latch nodes while `en`=0;
`en`=1 isolates them and fires the tail. Same pins, same polarity (dout = bl > br).

| device | W/L (um) | why |
|---|---|---|
| latch NMOS pair | 2.0 / 0.26 | longer L and 13x the gate area of the original input pair: lower Vt mismatch (1.0/0.26 still gave 4 errors per 1000 at 30 mV) |
| latch PMOS pair | 0.8 / 0.26 | same diffusion strip as the isolation devices (shared contacts need equal W) |
| isolation PMOS | 0.8 / 0.13 | |
| tail | 1.0 / 0.13 (2 fingers) | |
| output inverter | 0.5 / 1.0 | 2:1, balanced rise/fall for sg13_lv |
| dummy on q | 0.5 + 1.0, gate only | q sees the same load as qb |

### Sizing that was *not* changed

- `inv_dec`, `nand2_dec`, `nand3_dec`: equal NMOS/PMOS widths in the NANDs are the
  logical-effort result for a 0.3/0.6 unit inverter (series NMOS 2x / 3x, parallel PMOS
  1x). Simulated fall/rise at FO4: 50/49 ps (inv), 52/54 ps (nand2), 53/60 ps (nand3).
  (`nand2_dec`'s rotated NMOS stack is a layout-style issue, not a sizing one.)
- `dff`: a classic 6-NAND flip-flop; NAND2 0.6/0.6 and NAND3 0.9/0.6 follow the same rule.
- bitcell: cell ratio 1.43 (pull-down 0.5 / access 0.35). Read SNM 235 mV (20 % of VDD,
  typical corner); a cell ratio of 2 would only raise it to 258 mV, not worth redrawing
  the pitch-defining cell.

## Results (`sim/run.sh`, typical corner, 1.2 V)

See `sim/results.txt` for the latest run. Summary:

- write then read back: new cells return dout = din; the original pair returns the
  inverse for both values.
- write into a cell on a 128-row bitline (100 fF): 0.30 / 0.33 ns (din 0 / 1). The
  original driver writes the inverted value; started from the opposite cell state (so
  that it has to flip the cell) it needs ~0.6 ns.
- sense amp, +50 mV split: 156 ps en->dout, no static current (original: 298 ps, 66 uA).
- sense amp mismatch: wrong decisions out of 1000 Monte-Carlo samples at a 20 / 30 mV
  bitline split: 3-4 / 0-1 (original: 39-49 / 17-26; the sampling is not seeded, counts vary
  by a few between runs).

The simulations use the schematic netlists (no layout parasitics).

## Layout notes

General:

- Every transistor is a PDK PCell (`SG13_dev` nmos/pmos); devices in series or sharing a
  node are separate PCells overlapped on the shared S/D column.
- All gates are vertical poly; wherever a P and an N device share a gate they sit on one
  straight poly line (standard-cell style). Gate contacts sit in the channel between the
  P and N rows, jogged to the side away from any drain connection that crosses it.
- sense_amp / write_driver: width 3.11 um (the bitcell pitch), bl / br exactly over the bitcell's bit
  lines; sense_amp 11.06 um high, write_driver 10.86 um.
- Pins: `bl`/`br` Metal2, `en`/`dout`/`din` as in the originals except the write driver's
  `en`, which is a Metal1 strap: `write_driver_array` draws its enable rail(s) on
  Metal1 at the en pin's y-coordinate, so a Metal3 en pin (as in the original) leaves a
  Metal1 line through whatever the cell has at that height. The strap stops 0.15 um short
  of both edges: with a write mask each `en_i` covers only `write_size` drivers.
- Supply pins: the rails are full width, but each is drawn as abutting pieces and only a
  0.3 um piece carries the label. OpenRAM's arrays drop a supply via stack (with a Metal2
  landing) at the pin centre, so the pin must sit over free Metal2: the gnd pins sit on
  the cell's own Metal2 gnd strap, which also ties the two gnd rails together in metal.

### bitcells (cell_1rw, dummy_cell_1rw, replica_cell_1rw)

Drawn to the standard (logic) rules -- no SRAM marker layer. Floorplan, bottom to top
(cell boundary = rail centre lines, as in the PDK standard cells: rails, taps and their
contacts are centred on the boundary, so mirrored rows (`mirror.x = True`) share them by
overlapping identical shapes):

    gnd rail + P+ substrate tap (centred on y = 0)
    NMOS strip   bl |WL| q |qb| gnd |q| qb |WL| br      one diffusion: access and
                                                          pull-down share q / qb
    cross-coupling channel: q -> right gate (high track), qb -> left gate (low track)
    PMOS strip        q |qb| vdd |q| qb
    vdd rail + N+ well tap (centred on y = H)

The access gates are contacted on the left/right cell edge (x = 0, x = W) and strapped to
the Metal3 word line there; abutting cells share that contact stack. Bit lines are Metal2
over the outer S/D columns (x = 0.415 / 2.695). `dummy_cell_1rw`: the access devices do not
touch bl/br (no Via1 on the outer columns). `replica_cell_1rw`: qb tied to vdd (Metal1
bridge from the qb drain to the vdd column).

### decoder cells (inv_dec, nand2_dec, nand3_dec)

One row of the decoder / word-line driver per bitcell row, so the cells are as tall as the
bitcell (2.54 um). Standard-cell style: PMOS above NMOS on shared gate lines, gnd / vdd
rails centred on the cell boundary (OpenRAM's and2_dec/and3_dec put their supply pins
there, and the decoders mirror every other row, so neighbouring rows overlap identical
rail and tap shapes). Substrate / well taps sit under the rails at the left end of each
cell (x < 0.9), away from the transistors, so the NMOS row may start 0.27 above gnd.

How OpenRAM connects them (this fixes the pin geometry):

- decoder / predecoder inputs: Metal1 from the left at the pin's y, straight to the pin
  centre -- every input needs a free Metal1 track from the left cell edge, so the inputs
  sit at different heights (A, B, C);
- and2_dec/and3_dec: nand Y -> inv A in Metal1 (vertical at Y's x, then horizontal); Y and
  the inverter's A share one y, so that path is straight;
- word-line driver: a full-height Metal2 en line at nand2 B's x, plus a via on B --
  nand2_dec has no Metal2 of its own;
- decoder output / word line: from the inverter's Z (right edge).

Clearances this sets (OpenRAM's M1/Via1 landings are 0.29 x 0.21 um, its wires 0.16): input
pins at least 0.40 apart in y, so a landing on one input's track and a wire (or a second
landing, diagonally) on the next stay >= 0.18 apart (M1.b); inv Z is a pad 0.29 high and >=
M1 min area, so a landing on it is covered (OpenRAM then grows no min-area pad); the
predecoder jogs vertically from Z at the right edge, which therefore sits 0.18 + 0.08 clear
of the drain contacts.

### sense_amp

Floorplan, bottom to top (latch symmetric about the cell centre):

    gnd rail | tail NMOS [tail (en) gnd (en) tail] | NMOS pair (L=0.26) | cross-coupling
    channel | PMOS row: iso(en) . pair (L=0.26) . iso(en) | en poly bar | vdd rail
    | output PMOS row | gate channel | output NMOS row | gnd rail

Metal2, left to right: bl | en riser (tail bar .. iso bar; above it the vdd pin spot and
the dout via) | qb riser | q riser | gnd strap (ties the two gnd rails) | br.
Pins: bl/br Metal2 (full height), en Metal3 (full width), dout Metal3, vdd/gnd Metal1.

### write_driver

    dinb = !din
    nbl  = NAND(en, dinb) -> gbl = !nbl -> pull-down on bl  (W = 1.5 um)
    nbr  = NAND(din, en)  -> gbr = !nbr -> pull-down on br  (W = 1.5 um)

Floorplan, bottom to top:

    en strap (Metal1 pin) | gnd rail
    | row A NMOS: [nbl (en) x1 (dinb) gnd (din) x2 (en) nbr]    both NANDs, shared gnd
    | channel A: en (both gates, Metal1), dinb / din contacts, nbl / nbr output jogs
    | row A PMOS: [vdd (en) nbl (dinb) vdd (din) nbr (en) vdd]
    | vdd rail | row B PMOS: [gbl (nbl) vdd (din) dinb] [vdd (nbr) gbr]
    | channel B: nbl / dinb / nbr contacts, din contact + din Metal3 pin
    | row B NMOS: buffers + din inverter | pull-down gate contacts
    | pull-downs [bl (gbl) gnd] [gnd (gbr) br] | gnd rail (pin)

Metal2 risers across the vdd rail, left to right: gnd strap (ties the two gnd rails, jogs
to the cell centre above row B) | en (strap .. channel A) and nbl (channel A .. channel B)
on one track | dinb | din (Metal3 pin .. channel A) | nbr | vdd pin spot. Pins: en Metal1
strap, din Metal3 (both 0.15 um short of both edges), bl/br Metal2 (top edge), vdd/gnd
Metal1 rails.

### dff

5.10 x 7.56 um (the old cell: 19.07 x 5.635 um, Metal1 only): two transistor rows stacked,
Metal2 for everything that crosses between them, so the data/address flop rows shrink to
the width of the arrays above. Floorplan, bottom to top (vdd on top / gnd at the bottom as
the old cell: dff_array mirrors odd rows, dff_buf continues both rails into its inverters):

    gnd rail + P+ substrate tap (centred on y = 0)
    row A  NMOS   NAND3 net6 (0.9 series) | NAND2 net4 || NAND2 net1
           channel: Metal1 tracks clk+net1 / net2 / net4 / net6
           PMOS
    vdd strap + N+ well tap, gnd strap (both full width, tied to the cell's rails in Metal2)
    row B  NMOS   NAND2 net2 (D) || NAND2 Q | NAND2 net11
           channel: Metal1 tracks net6 / Q / net4 + net11
           PMOS
    vdd rail + N+ well tap (centred on y = H)

Columns at the 0.51 contacted-gate pitch; gate inputs contacted in the channel, a net is a
Metal1 track at its own height there. Gate outputs leave the NMOS and PMOS output columns
through Via1 into Metal2, so no output jog blocks a channel track.

Pins, as OpenRAM's dff_array / dff_buf(_array) use them (all Metal2, as upstream):

- clk: a full-height Metal2 strip, m2_width wide: the array's own clk strip lands on it and
  its Metal3 clk rail (y = 1.02 above the array) only adds a Via2;
- D: a Metal2 pad (the escape router / row-address route drop a via stack on it);
- Q: a Metal2 pad near the top, 0.21 high, centred on Q's PMOS output column: dff_buf runs
  a Metal2 path of the pin's height from it to its inverter on the right (nothing else on
  Metal2 that high up), the data channel route drops a via stack on its upper edge, the
  column-address channel climbs from there;
- vdd / gnd: full-width Metal1 rails (dff_buf extends them by its own width). dff_array
  drops its supply via stacks on their left (vdd, +0.205 in column 0) and right (gnd) ends,
  i.e. on the cell corners, with a 0.2 x 0.72 Metal2 landing: the top corners are kept
  clear of Metal2, a gnd Metal2 pad covers the bottom-right one.

## Integration into OpenRAM

    klayout -b -r lib/export_openram.py -rd cell=<cell>

flattens the cell into `technology/ihp/gds_lib/` (dropping the PCells' internal
pin/marker shapes) and copies `<cell>.lvs.spice` / `<cell>.spice` to `lvs_lib/` /
`sp_lib/`. `tech.py` maps the write driver's `en` to Metal1 (`layer_override_per_cell`).
With the previous 4.28 um-pitch sense_amp / write_driver, `small_config_ihp` built DRC 0 /
LVS clean, 301 x 174.9 um. Things that macro build exposed, all handled in the cells:

- supply pin placement (see Layout notes) -- a centred pin put the array's via stack on
  the write driver's bitline pins (M2 spacing) and on the sense amp's qb riser (short);
- the write driver's en strap must not reach the cell edges (write mask, see above);
- the sense amp's en strap sits at y=2.6: at y=1.7 the bank's s_en via landed under the
  top-level w_en route (OpenRAM's control-to-bank router does not see that via).

Still open: the functional simulation and re-characterisation (`macros/sim_ihp.sh`) of
the macro with the 3.11 um-pitch cells; sense-enable timing for the latch sense amp.
