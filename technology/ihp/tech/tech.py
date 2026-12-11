# See LICENSE for licensing information.
#
# Copyright (c) 2024 IHP SG13G2 Technology Port
# Master's Thesis Project
#
import os
from openram import drc as d

"""
File containing the process technology parameters for IHP SG13G2 (130nm BiCMOS).
"""

###################################################
# Custom modules
###################################################

# This uses the default classes to instantiate module from
# '$OPENRAM_HOME/compiler/modules'.
# Using tech_modules['cellname'] you can override each class by providing a custom
# implementation in '$OPENRAM_TECHDIR/modules/'
tech_modules = d.module_type()

# PARAMETRIC GENERATION MODE:
# Comment out these lines to use parametric logic gates (pinv, pnand2, pnand3)
# instead of library cells. This means no GDS/SPICE files needed for decoder logic!
# 
# NOTE: The parametric gates may be larger than hand-optimized standard cells,
# but they work without requiring any library files.
#
# Use the IHP foundry standard cells (sg13g2_inv_2 / nand2_2 / nand3_1, renamed to
# the module names) for the row-decoder logic instead of parametrically generating
# them. These are foundry-DRC/LVS-clean and 5nm-grid-clean.
tech_modules['nand2_dec'] = 'nand2_dec'
tech_modules['nand3_dec'] = 'nand3_dec'
tech_modules['inv_dec'] = 'inv_dec'


###################################################
# Custom cell properties
###################################################
cell_properties = d.cell_properties()

# IHP standard logic cell height (for inverters, NAND, NOR, etc.)
# Using a standard cell height compatible with IHP's 1.2V low-voltage transistors
# Height = 14 * m1_pitch = 14 * 0.34um = 4.76um
cell_properties.logic_cell_height = 4.76

# IHP bitcell_1port properties
cell_properties.bitcell_1port.mirror.x = True     # rows share rails and taps
cell_properties.bitcell_1port.mirror.y = False
cell_properties.bitcell_1port.end_caps = False
cell_properties.bitcell_1port.boundary_layer = "boundary"
cell_properties.bitcell_1port.port_order = ['bl', 'br', 'wl', 'vdd', 'gnd']
cell_properties.bitcell_1port.port_types = ["OUTPUT", "OUTPUT", "INPUT", "POWER", "GROUND"]
cell_properties.bitcell_1port.wl_layer = "m3"
cell_properties.bitcell_1port.bl_layer = "m2"
cell_properties.bitcell_1port.vdd_layer = "m1"
cell_properties.bitcell_1port.vdd_dir = "H"
cell_properties.bitcell_1port.gnd_layer = "m1"
cell_properties.bitcell_1port.gnd_dir = "H"
cell_properties.bitcell_1port.storage_nets = ['q', 'qb']

# Decoder cell properties - needed because we use library cells (tech_modules above).
# The foundry cells label their output "Y" and supplies "VDD"/"VSS"; map OpenRAM's
# Z/vdd/gnd onto them. GDS cell names were renamed to match the module names, so the
# default name lookup (cell_name = module name) resolves correctly without a names[].
cell_properties.inv_dec.port_order = ['A', 'Z', 'vdd', 'gnd']
cell_properties.inv_dec.port_map = {'A': 'A', 'Z': 'Y', 'vdd': 'VDD', 'gnd': 'GND'}
cell_properties.nand2_dec.port_order = ['A', 'B', 'Z', 'vdd', 'gnd']
cell_properties.nand2_dec.port_map = {'A': 'A', 'B': 'B', 'Z': 'Y', 'vdd': 'VDD', 'gnd': 'GND'}
cell_properties.nand3_dec.port_order = ['A', 'B', 'C', 'Z', 'vdd', 'gnd']
cell_properties.nand3_dec.port_map = {'A': 'A', 'B': 'B', 'C': 'C', 'Z': 'Y', 'vdd': 'VDD', 'gnd': 'GND'}
# Note: write_driver GDS cell was renamed from 'write_drv' to 'write_driver' to match module name

###################################################
# Custom layer properties
###################################################
layer_properties = d.layer_properties()

###################################################
# Special purposes (for GDS text labels)
###################################################
# IHP uses datatype 25 for text labels on metal layers
# This tells processLabelPins which datatype to scan for text on each GDS layer number
special_purposes = {
    8:  25,   # Metal1 text labels   (8,25)  present in all GDS cells
    10: 25,   # Metal2 text labels  (10,25)  present in write_driver.gds
    30: 25,   # Metal3 text labels  (30,25)  present in bitcell cells
    50: 25,   # Metal4 text labels  (50,25)  for future cells
    67: 25,   # Metal5 text labels  (67,25)  for future cells
    126: 25,  # TopMetal1 text labels         for future cells
    134: 25,  # TopMetal2 text labels         for future cells
}

###################################################
# Layer override for pin extraction
###################################################
# Maps text label layer to the metal drawing layer for shape extraction
# When a text is found on 8/25, look for shapes on 8/0 (Metal1)
# When a text is found on 30/25, look for shapes on 30/0 (Metal3)

# IHP SG13G2 Pin and Text layer definitions
# Pin layers (x/2) define electrical connection points for LVS/extraction
# Text layers (x/25) provide human-readable net names
pin_layers = {
    'activ': (1, 2),      # Active pin layer
    'gatpoly': (5, 2),    # GatPoly pin layer
    'metal1': (8, 2),     # Metal1 pin layer
    'metal2': (10, 2),    # Metal2 pin layer
    'metal3': (30, 2),    # Metal3 pin layer
}

text_layers = {
    'metal1': (8, 25),    # Metal1 text layer
    'metal2': (10, 25),   # Metal2 text layer
    'metal3': (30, 25),   # Metal3 text layer
}

# GDS purposes (datatypes) OpenRAM uses when writing a layout pin. pin_layout
# emits three shapes per pin: the drawing box on the layer's regular purpose
# (x/0), a pin-marker box on `pin_purpose`, and the net-name label on
# `label_purpose`. IHP SG13G2 puts pin markers on datatype 2 and text labels on
# datatype 25 for every metal/poly/active layer (Metal1 = 8/2 pin, 8/25 text,
# etc.), matching the hand-drawn library cells. Without these globals pin_layout
# falls back to the drawing purpose, so generated cells carried no (x/2) pin shape
# and wrote the label onto the drawing layer (x/0) - which loses the port markers
# the extractor needs (LVS sees unnamed $-nets) and omits the required pin layer.
pin_purpose = 2       # all IHP pin markers are on datatype 2
label_purpose = 25    # metal/topmetal text labels are on datatype 25

# Per-layer label datatype exceptions. label_purpose = 25 is right for the metal
# layers (Metal1.text = 8/25 etc., which the LVS deck reads for net naming), but
# Activ and GatPoly have no text/25 layer - their label layers are Activ.label
# (1/1) and GatPoly.label (5/1). The transistor terminal pins ptx emits (S/D on
# Activ, G on GatPoly) would otherwise land on undefined 1/25 and 5/25. Keyed by
# the pin's drawing layer number -> (label layer number, label datatype); the
# drawing layer is unchanged so only the text purpose is redirected. pin_layout
# consults this via layer_override_purpose.
layer_override_purpose = {
    1: (1, 1),   # Activ terminal labels -> Activ.label (1/1)
    5: (5, 1),   # GatPoly terminal labels -> GatPoly.label (5/1)
}

layer_override = {
    # Bitcell pins (Metal2 bl/br, Metal3 wl)
    'bl':     (10, 0),   # Bitline on Metal2
    'br':     (10, 0),   # Bitline bar on Metal2
    'wl':     (30, 0),   # Wordline on Metal3

    # Power / ground (Metal1 on all hand-made cells)
    'vdd':    (8, 0),   # VDD on Metal1
    'gnd':    (8, 0),   # GND on Metal1
    # Uppercase variants used in IHP stdcell decoder cells
    'VDD':    (8, 0),
    'VSS':    (8, 0),
    'GND':    (8, 0),

    # Sense amp / write driver data pins
    'en':     (30, 0),   # Enable on Metal3
    'dout':   (30, 0),   # Data out on Metal3
    'din':    (30, 0),   # Data in on Metal3
    'web':    (8, 0),    # Write enable bar on Metal1

    # Decoder cell logic pins (used by inv_dec/nand2_dec/nand3_dec on Metal1)
    # GDS text labels are uppercase; OpenRAM expects Z but GDS uses Y — handled by port_map
    'A':      (8, 0),
    'B':      (8, 0),
    'C':      (8, 0),
    'Y':      (8, 0),    # Output in IHP stdcell GDS (mapped to Z by port_map)
    'Z':      (8, 0),    # Output name OpenRAM uses internally
}

# Per-cell layer overrides - takes precedence over global layer_override
# Format: {'cell_name': {'pin_name': (layer, datatype)}}
layer_override_per_cell = {
    # Add per-cell overrides here if a pin needs a different layer than the global layer_override
    # write_driver_array draws its enable rail on Metal1 at the cell's en pin, so the
    # write driver has en as a full-width Metal1 strap.
    'write_driver': {'en': (8, 0)},
    # the flop's pins are on Metal2, as OpenRAM's dff_array / dff_buf expect
    'dff': {'D': (10, 0), 'Q': (10, 0), 'clk': (10, 0)},
}

###################################################
# GDS file info
###################################################

GDS = {}
# GDS units for IHP SG13G2
# Database unit = 0.001 micron (1nm per database unit). This MATCHES the IHP PDK:
# sg13g2_stdcell.gds, the foundry SRAM macros, and sg13g2.lyt (<dbu>0.001</dbu>)
# are all 1nm DBU. The 5nm manufacturing grid is enforced separately via
# drc["grid"] = 0.005 (do NOT lower the DBU to 5nm — that would desync from the PDK).
GDS["unit"] = (0.001, 1e-9)
# default label zoom
GDS["zoom"] = 0.05

###################################################
# Interconnect stacks
###################################################

poly_stack = ("poly", "contact", "m1")
active_stack = ("active", "contact", "m1")
m1_stack = ("m1", "via1", "m2")
m2_stack = ("m2", "via2", "m3")
m3_stack = ("m3", "via3", "m4")
m4_stack = ("m4", "via4", "m5")

# Added to support ROM generation
lef_rom_interconnect = ["m1", "m2", "m3", "m4", "m5"]

# LEF database units per micron (matches the 0.001 um GDS database unit)
lef_units = 1000

# Supply ring around the capped bitcell array. The bitcells carry vdd and gnd as
# horizontal m1 rails, so both supplies reach the ring through the dummy columns
# on the left and right.
power_ring_top = True
power_ring_bottom = True
power_ring_left = True
power_ring_right = True
connect_ring_top = []
connect_ring_bottom = []
connect_ring_left = ['vdd', 'gnd']
connect_ring_right = ['vdd', 'gnd']
# At the minimum pitch (0.2 um rails, 0.41 um pitch) the supply router's keep-out
# around one rail covers the neighbouring opposite-net rail, so neither is reachable.
power_ring_width = 0.5
power_ring_pitch = 1.2

layer_indices = {"poly": 0,
                 "active": 0,
                 "m1": 1,
                 "m2": 2,
                 "m3": 3,
                 "m4": 4,
                 "m5": 5}

# The FEOL stacks get us up to m1
feol_stacks = [poly_stack,
               active_stack]

# The BEOL stacks are m1 and up
beol_stacks = [m1_stack,
               m2_stack,
               m3_stack,
               m4_stack]

layer_stacks = feol_stacks + beol_stacks

preferred_directions = {"poly": "V",
                        "active": "V",
                        "m1": "H",
                        "m2": "V",
                        "m3": "H",
                        "m4": "V",
                        "m5": "H"}

###################################################
# Power grid
###################################################
# Use M3/M4
power_grid = m3_stack

###################################################
# GDS Layer Map
###################################################

# Create the GDS layer map using internal names
layer = {}
layer["active"]  = (1, 0)
# NOTE: pwell is intentionally NOT mapped. In IHP SG13G2 the only drawn well is
# NWell (31/0); the real PWell (46/0) is reserved/internal and is *derived* by the
# DRC/LVS decks as the absence of NWell (pwell = not(nwell)). Mapping pwell to
# (31,0) — the same code as NWell — made OpenRAM paint NWell over every NMOS region
# and every P+ substrate tap, so the deck read NMOS bulk as NWell (LVS bulk error)
# and flagged the P+ taps as "P+ Activ in NWell" (pSD.c). With pwell unmapped, all
# OpenRAM pwell-drawing is skipped (every use is guarded by `"pwell" in layer`):
# NMOS sits in derived substrate/pwell and PMOS still gets its NWell.
layer["nwell"]   = (31, 0)  # NWell for PMOS transistors
layer["nimplant"]= (7, 0)   # nSD (N+ Source/Drain implant), nSD.drawing
layer["pimplant"]= (14, 0)  # pSD (P+ Source/Drain implant), pSD.drawing
layer["poly"]    = (5, 0)   # GatPoly.drawing
layer["contact"] = (6, 0)   # Cont.drawing
layer["m1"]      = (8, 0)   # Metal1.drawing
layer["m1pin"]   = (8, 2)   # Metal1.pin  (pin shape datatype — present in GDS cells)
layer["m1text"]  = (8, 25)  # Metal1.text (text/label datatype)
layer["via1"]    = (19, 0)  # Via1.drawing
layer["m2"]      = (10, 0)  # Metal2.drawing
layer["m2pin"]   = (10, 2)  # Metal2.pin  (pin shape datatype — present in GDS cells)
layer["m2text"]  = (10, 25) # Metal2.text (text/label datatype)
layer["via2"]    = (29, 0)  # Via2.drawing
layer["m3"]      = (30, 0)  # Metal3.drawing
layer["m3pin"]   = (30, 2)  # Metal3.pin  (pin shape datatype — present in GDS cells)
layer["m3text"]  = (30, 25) # Metal3.text (text/label datatype)
layer["via3"]    = (49, 0)  # Via3.drawing
layer["m4"]      = (50, 0)  # Metal4.drawing
layer["m4pin"]   = (50, 2)  # Metal4.pin
layer["m4text"]  = (50, 25) # Metal4.text
layer["via4"]    = (66, 0)  # Via4.drawing
layer["m5"]      = (67, 0)  # Metal5.drawing
layer["m5pin"]   = (67, 2)  # Metal5.pin
layer["m5text"]  = (67, 25) # Metal5.text
layer["via5"]    = (81, 0)  # Via5.drawing (M5 → TopMetal1)
layer["topvia1"] = (125, 0) # TopVia1.drawing (TopMetal1 → TopMetal2)
layer["tm1"]     = (126, 0) # TopMetal1.drawing
layer["tm1pin"]  = (126, 2) # TopMetal1.pin
layer["tm1text"] = (126, 25)# TopMetal1.text
layer["topvia2"] = (133, 0) # TopVia2.drawing
layer["tm2"]     = (134, 0) # TopMetal2.drawing
layer["tm2pin"]  = (134, 2) # TopMetal2.pin
layer["tm2text"] = (134, 25)# TopMetal2.text
# layer["text"]    = (239, 0)
layer["text"]     = (63, 0)  # TEXT.drawing — GDS layer for debug text/annotation
layer["boundary"] = (16, 0)  # DigiBnd.drawing
layer["prboundary"] = (189, 4) # prBoundary (KLayout stdcell boundary, datatype 4)

use_purpose = {}

# Layer names for external PDKs
layer_names = {}
layer_names["active"]    = "Activ"
layer_names["pwell"]     = "NWell"       # IHP uses NWell.drawing (31,0) for both
layer_names["nwell"]     = "NWell"
layer_names["nimplant"]  = "nSD"
layer_names["pimplant"]  = "pSD"
layer_names["poly"]      = "GatPoly"
layer_names["contact"]   = "Cont"
layer_names["m1"]        = "Metal1"
layer_names["m1pin"]     = "Metal1.pin"
layer_names["m1text"]    = "Metal1.text"
layer_names["via1"]      = "Via1"
layer_names["m2"]        = "Metal2"
layer_names["m2pin"]     = "Metal2.pin"
layer_names["m2text"]    = "Metal2.text"
layer_names["via2"]      = "Via2"
layer_names["m3"]        = "Metal3"
layer_names["m3pin"]     = "Metal3.pin"
layer_names["m3text"]    = "Metal3.text"
layer_names["via3"]      = "Via3"
layer_names["m4"]        = "Metal4"
layer_names["m4pin"]     = "Metal4.pin"
layer_names["m4text"]    = "Metal4.text"
layer_names["via4"]      = "Via4"
layer_names["m5"]        = "Metal5"
layer_names["m5pin"]     = "Metal5.pin"
layer_names["m5text"]    = "Metal5.text"
layer_names["via5"]      = "Via5"
layer_names["topvia1"]   = "TopVia1"
layer_names["tm1"]       = "TopMetal1"
layer_names["tm1pin"]    = "TopMetal1.pin"
layer_names["tm1text"]   = "TopMetal1.text"
layer_names["topvia2"]   = "TopVia2"
layer_names["tm2"]       = "TopMetal2"
layer_names["tm2pin"]    = "TopMetal2.pin"
layer_names["tm2text"]   = "TopMetal2.text"
layer_names["text"]      = "TEXT"
layer_names["boundary"]  = "DigiBnd"
layer_names["prboundary"]= "prBoundary"

###################################################
# DRC/LVS Rules Setup
###################################################

#technology parameter
parameter={}
# IHP Act.a: minimum Activ (diffusion) width is 0.15um. The transistor width sets
# the active height, so the minimum device width must be >= 0.15um or every
# minimum-size transistor violates Act.a. (Was 0.13 -> raised to 0.15.)
parameter["min_tx_size"] = 0.15
parameter["beta"] = 2.5

parameter["6T_inv_nmos_size"] = 0.45
parameter["6T_inv_pmos_size"] = 0.30
parameter["6T_access_size"] = 0.30

drclvs_home=os.environ.get("DRCLVS_HOME")

drc = d.design_rules("ihp")

###################################################
# IHP PDK rule-deck adapter
#
# Single source of truth for every numeric DRC value: the IHP PDK's own
# rule deck JSON (sg13g2_tech_default.json). Instead of hand-transcribing
# foundry numbers as literals (which silently drift from the PDK and cause
# DRC failures), each drc[...] key below is sourced from that deck via
# ihp_rule("<RuleName>", <fallback>). If the rule is absent from the deck
# (or the deck cannot be loaded) we warn once and fall back to the literal,
# so a missing/renamed rule degrades gracefully instead of crashing.
#
# JSON rule names use an underscore for the first separator (M1.b -> "M1_b",
# Cnt.g2 -> "Cnt_g2", NW.c1 -> "NW_c1"). Metal layers M2..M5 and vias V2..V4
# share the generic "Mn_*"/"Vn_*" rule families in the deck.
###################################################
import json as _json

def _load_ihp_rule_deck():
    _root = (os.environ.get("IHP_PDK_ROOT")
             or os.environ.get("PDK_ROOT")
             or os.path.expanduser("~/IHP-Open-PDK"))
    _path = os.path.join(_root, "ihp-sg13g2", "libs.tech", "klayout",
                         "tech", "drc", "rule_decks", "sg13g2_tech_default.json")
    try:
        with open(_path) as _f:
            return _json.load(_f).get("drc_rules", {}), _path
    except Exception as _e:
        print("WARNING [ihp tech]: could not load IHP rule deck '{}': {}. "
              "All DRC rules will use hand-coded fallbacks.".format(_path, _e))
        print("Set IHP_PDK_ROOT to your checkout of https://github.com/IHP-GmbH/IHP-Open-PDK "
              "(source setup_ihp.sh from the repository root).")
        return {}, _path

_IHP_RULES, _IHP_RULES_PATH = _load_ihp_rule_deck()
_IHP_RULE_WARNED = set()

def ihp_rule(name, fallback, scale=1.0):
    """Return an IHP DRC rule value from the PDK deck (the authoritative source),
    scaled if needed (e.g. density fraction -> percent). Warn once and fall back
    to the given literal when the rule is missing or non-numeric in the deck."""
    val = _IHP_RULES.get(name)
    if isinstance(val, (int, float)):
        return round(val * scale, 6)
    if name not in _IHP_RULE_WARNED:
        _IHP_RULE_WARNED.add(name)
        print("WARNING [ihp tech]: rule '{}' not found in IHP deck; "
              "using fallback {}".format(name, fallback))
    return fallback

#grid size
# IHP uses a 1nm GDS database unit (GDS["unit"]) but a 5nm manufacturing grid.
# Snap all OpenRAM-generated geometry (routing, vias, straps) to the 5nm grid so
# the macro is fab-clean (no off-grid edges at mask fracturing). The DBU itself
# stays at 1nm to match the IHP PDK / foundry GDS deliverables.
drc["grid"] = ihp_rule("grid", 0.005)

#DRC/LVS test set_up
drc["drc_rules"]=None
drc["lvs_rules"]=None
drc["layer_map"]=os.environ.get("OPENRAM_TECH") + "/ihp/layers.map"

# minwidth_tx with contact (no dog bone transistors)
# Act.a: min Activ width sets the minimum transistor width.
drc["minwidth_tx"] = ihp_rule("Act_a", 0.15)
drc["minlength_channel"] = ihp_rule("Gat_a", 0.13)     # Gat.a: min GatPoly (channel) length

# IHP SG13G2 Well Rules (sourced from IHP rule deck)
drc["pwell_to_nwell"] = ihp_rule("NW_b1", 1.80)        # NW.b1: Min. PWell width between NWell regions (different net)
drc["nwell_to_nwell"] = ihp_rule("NW_b", 0.62)         # NW.b: Min. NWell space or notch (same net)
# NWell (31/0) layer design rules
drc["nwell_minwidth"] = ihp_rule("NW_a", 0.62)                         # NW.a: Min. NWell width
drc["nwell_minspace"] = ihp_rule("NW_b", 0.62)                         # NW.b: Min. NWell space or notch (same net)
drc["pwell_width_between_nwell"] = ihp_rule("NW_b1", 1.80)             # NW.b1: Min. PWell width between NWell regions (different net)
drc["nwell_enclosure_pactiv"] = ihp_rule("NW_c", 0.31)                 # NW.c: Min. NWell enclosure of P+Activ not inside ThickGateOx
drc["nwell_enclosure_pactiv_thick"] = ihp_rule("NW_c1", 0.62)          # NW.c1: Min. NWell enclosure of P+Activ inside ThickGateOx
drc["nwell_to_nactiv"] = ihp_rule("NW_d", 0.31)                        # NW.d: Min. NWell space to external N+Activ not inside ThickGateOx
drc["nwell_to_nactiv_thick"] = ihp_rule("NW_d1", 0.62)                 # NW.d1: Min. NWell space to external N+Activ inside ThickGateOx
drc["nwell_enclosure_nwell_tie"] = ihp_rule("NW_e", 0.24)              # NW.e: Min. NWell enclosure of NWell tie in N+Activ (not ThickGateOx)
drc["nwell_enclosure_nwell_tie_thick"] = ihp_rule("NW_e1", 0.62)       # NW.e1: Min. NWell enclosure of NWell tie in N+Activ (ThickGateOx)
drc["nwell_to_substrate_tie"] = ihp_rule("NW_f", 0.24)                 # NW.f: Min. NWell space to substrate tie in P+Activ (not ThickGateOx)
drc["nwell_to_substrate_tie_thick"] = ihp_rule("NW_f1", 0.62)          # NW.f1: Min. NWell space to substrate tie in P+Activ (ThickGateOx)

drc["nwell_enclose_active_thickgateox"] = ihp_rule("NW_c1", 0.62)      # NW.c1

drc.add_layer("nwell",
              width=ihp_rule("NW_a", 0.62),     # NW.a: Min. NWell width
              spacing=ihp_rule("NW_b", 0.62))   # NW.b: Min. NWell space
# pwell is not a drawn layer in IHP SG13G2 (derived as not(nwell)); these are
# placeholder constants, not foundry rules, so they stay as literals.
drc.add_layer("pwell",
              width=0.2,
              spacing=0.2)

drc.add_layer("poly",
              width=ihp_rule("Gat_a", 0.13),     # Gat.a: Min. GatPoly width
              spacing=ihp_rule("Gat_b", 0.18))   # Gat.b: Min. GatPoly space or notch

# IHP SG13G2 GatPoly layer design rules (sourced from IHP rule deck)
drc["poly_minwidth"] = ihp_rule("Gat_a", 0.13)              # Gat.a: Min. GatPoly width
drc["poly_channel_lv_nfet"] = ihp_rule("Gat_a1", 0.13)     # Gat.a1: Min. width for 1.2V NFET channel length
drc["poly_channel_lv_pfet"] = ihp_rule("Gat_a2", 0.13)     # Gat.a2: Min. width for 1.2V PFET channel length
drc["poly_channel_mv_nfet"] = ihp_rule("Gat_a3", 0.45)     # Gat.a3: Min. width for 3.3V NFET channel length
drc["poly_channel_mv_pfet"] = ihp_rule("Gat_a4", 0.40)     # Gat.a4: Min. width for 3.3V PFET channel length
drc["poly_minspace"] = ihp_rule("Gat_b", 0.18)             # Gat.b: Min. GatPoly space or notch
drc["poly_mv_space"] = ihp_rule("Gat_b1", 0.25)            # Gat.b1: Min. space between unrelated 3.3V GatPoly over Activ
drc["poly_extension_over_active"] = ihp_rule("Gat_c", 0.18) # Gat.c: Min. GatPoly extension over Activ (end cap)
drc["poly_to_active"] = ihp_rule("Gat_d", 0.07)            # Gat.d: Min. GatPoly space to Activ
drc["poly_minarea"] = ihp_rule("Gat_e", 0.09)             # Gat.e: Min. GatPoly area (μm²)
# Note: Gat.f enforces no 45°/90° angles on GatPoly over Activ - requires manual checking
# Note: Gat.g: Min. width 0.16 for bent shapes if bend length > 0.39µm

# IHP SG13G2 GatPoly:filler (dummy poly) rules. OpenRAM does not generate fillers,
# so these are documentation only; values that map cleanly are sourced from the deck.
drc["poly_filler_maxwidth"] = ihp_rule("GFil_a", 5.00)         # GFil.a: Max. GatPoly:filler width
drc["poly_filler_minwidth"] = ihp_rule("GFil_b", 0.70)         # GFil.b: Min. GatPoly:filler width
drc["poly_filler_minspace"] = ihp_rule("GFil_c", 0.80)         # GFil.c: Min. GatPoly:filler space
drc["poly_filler_to_activ"] = ihp_rule("GFil_d", 1.10)         # GFil.d: Min. space to Activ/GatPoly/Cont
drc["poly_filler_to_nwell"] = ihp_rule("GFil_e", 1.10)         # GFil.e: Min. space to NWell/nBuLay
drc["poly_filler_to_trans"] = ihp_rule("GFil_f", 1.10)         # GFil.f: Min. space to TRANS
drc["poly_global_density_min"] = ihp_rule("GFil_g", 15.0, scale=100)  # GFil.g: Min. global GatPoly density (%)
drc["poly_nofill_maxarea"] = ihp_rule("GFil_i", 400.0)         # GFil.i: Max. GatPoly:nofill area (μm²)
drc["poly_filler_ext_activ_filler"] = 0.18   # GFil.j: deck GFil_j is a density count, not this
                                             # extension; kept as the documented 0.18 literal.

drc["poly_extend_active"] = ihp_rule("Gat_c", 0.18)        # Gat.c: GatPoly extension over Activ
drc["poly_to_contact"]=0.07               # compiler poly-to-contact spacing (not a single raw rule)
drc["minarea_poly"]=0.0                   # intentionally 0 (disables generic poly min-area path; poly_minarea above carries Gat.e)

drc.add_layer("active",
              width=ihp_rule("Act_a", 0.15),     # Act.a: Min. Activ width
              spacing=ihp_rule("Act_b", 0.21),   # Act.b: Min. Activ space or notch
              area=ihp_rule("Act_d", 0.122))     # Act.d: Min. Activ area. Passed here so the
                              # compiler-read key "minarea_active" is populated, enabling the
                              # well-tap active-area extension in contact.py.

drc.add_enclosure("nwell",
                  layer="active",
                  enclosure=ihp_rule("NW_c", 0.31))  # NW.c: NWell enclosure of P+Activ
drc.add_enclosure("pwell",
                  layer="active",
                  enclosure=0.05)   # pwell undrawn in IHP; placeholder literal

drc.add_enclosure("implant",
                  layer="active",
                  enclosure=0.02)  # Cnt.g2: pSD/nSD must overlap Cont on Activ by 0.09.
                                   # Cont sits active_enclosure_contact (0.07) inside Activ,
                                   # so implant must extend >= 0.09-0.07 = 0.02 beyond Activ.
                                   # NOTE: pSD.c (0.18 enclosure of P+Activ in NWell) is NOT
                                   # fixed here — bumping this generic key to 0.18 grows every
                                   # implant and creates 0.24um pSD.b notches between abutted
                                   # PMOS rows (delay_chain/decoder). pSD.c needs a merge-based
                                   # compiler fix, not a global enclosure bump.
drc.add_enclosure("implant",
                  layer="contact",
                  enclosure=0)
drc["implant_to_contact"]=0.025
# The generic "implant" layer width/space are OpenRAM placeholders (not raw IHP
# rules); the real per-implant rules live under nsd/psd below. Min-area = pSD.k.
drc.add_layer("implant",
              width=0.045,
              spacing=0.045,
              area=ihp_rule("pSD_k", 0.25))     # pSD.k: Min. pSD area (μm²)

# IHP SG13G2 nSD (N+ Source/Drain) layer (layer 7/0). The deck has no standalone
# nSD width/space rule (nSD is derived = not(pSD or nSD:block)); use pSD.a/.b sizing.
drc.add_layer("nsd",
              width=ihp_rule("pSD_a", 0.31),
              spacing=ihp_rule("pSD_b", 0.31))

# IHP SG13G2 nSD:block layer design rules (sourced from IHP rule deck)
drc["nsd_block_minwidth"] = ihp_rule("nSDB_a", 0.31)       # nSDB.a: Min. nSD:block width
drc["nsd_block_minspace"] = ihp_rule("nSDB_b", 0.31)       # nSDB.b: Min. nSD:block space or notch
drc["nsd_block_to_psd"] = ihp_rule("nSDB_c", 0.31)         # nSDB.c: Min. nSD:block space to pSD
# nSDB.d: Overlap of nSD:block and pSD is allowed
drc["nsd_block_to_cont"] = ihp_rule("nSDB_e", 0.00)        # nSDB.e: Min. nSD:block space to Cont

# IHP SG13G2 pSD (P+ Source/Drain) layer (layer 14/0).
drc.add_layer("psd",
              width=ihp_rule("pSD_a", 0.31),
              spacing=ihp_rule("pSD_b", 0.31))

# IHP SG13G2 pSD layer detailed design rules (sourced from IHP rule deck)
drc["psd_minwidth"] = ihp_rule("pSD_a", 0.31)                       # pSD.a: Min. pSD width
drc["psd_minspace"] = ihp_rule("pSD_b", 0.31)                       # pSD.b: Min. pSD space or notch
drc["psd_enclosure_pactiv_nwell"] = ihp_rule("pSD_c", 0.18)         # pSD.c: Min. pSD enclosure of P+Activ in NWell
drc["psd_enclosure_pactiv_pwell"] = ihp_rule("pSD_c1", 0.03)        # pSD.c1: Min. pSD enclosure of P+Activ in PWell
drc["psd_to_nactiv_pwell"] = ihp_rule("pSD_d", 0.18)               # pSD.d: Min. pSD space to unrelated N+Activ in PWell
drc["psd_to_nactiv_nwell"] = ihp_rule("pSD_d1", 0.03)             # pSD.d1: Min. pSD space to N+Activ in NWell
drc["psd_overlap_activ_abutted_tie"] = ihp_rule("pSD_e", 0.30)    # pSD.e: Min. pSD overlap of Activ for abutted substrate tie
drc["activ_ext_psd_abutted_tie"] = ihp_rule("pSD_f", 0.30)        # pSD.f: Min. Activ extension over pSD for abutted NWell tie
drc["abutted_tie_activ_area"] = ihp_rule("pSD_g", 0.09)           # pSD.g: Min. N+/P+Activ area (μm²) for abutted tie
drc["psd_enclosure_pfet_gate"] = ihp_rule("pSD_i", 0.30)          # pSD.i: Min. pSD enclosure of PFET gate not inside ThickGateOx
drc["psd_enclosure_pfet_gate_thick"] = ihp_rule("pSD_i1", 0.40)   # pSD.i1: Min. pSD enclosure of PFET gate inside ThickGateOx
drc["psd_to_nfet_gate"] = ihp_rule("pSD_j", 0.30)                 # pSD.j: Min. pSD space to NFET gate not inside ThickGateOx
drc["psd_to_nfet_gate_thick"] = ihp_rule("pSD_j1", 0.40)          # pSD.j1: Min. pSD space to NFET gate inside ThickGateOx
drc["psd_minarea"] = ihp_rule("pSD_k", 0.25)                      # pSD.k: Min. pSD area (μm²)
drc["psd_min_enclosed_area"] = ihp_rule("pSD_l", 0.25)            # pSD.l: Min. pSD enclosed area (μm²)
drc["psd_to_n_poly_resistor"] = ihp_rule("pSD_m", 0.18)          # pSD.m: Min. pSD space to n-type poly resistors
drc["psd_enclosure_p_poly_resistor"] = ihp_rule("pSD_n", 0.18)   # pSD.n: Min. pSD enclosure of p-type poly resistors

drc.add_layer("contact",
              width=ihp_rule("Cnt_a", 0.16),     # Cnt.a: Min. and max. Cont width (exact size)
              spacing=ihp_rule("Cnt_b", 0.18))   # Cnt.b: Min. Cont space

# IHP SG13G2 Contact (Cont 6/0) layer design rules (sourced from IHP rule deck)
drc["contact_width"] = ihp_rule("Cnt_a", 0.16)                 # Cnt.a: Min. and max. Cont width (square only)
drc["contact_spacing"] = ihp_rule("Cnt_b", 0.18)               # Cnt.b: Min. Cont space
drc["contact_spacing_array"] = ihp_rule("Cnt_b1", 0.20)        # Cnt.b1: Min. space in array (>4 rows & >4 cols)
drc["contact_array_spacing_direction"] = "one" # Cnt.b1 note: Only required in one direction
drc["active_enclosure_contact"] = ihp_rule("Cnt_c", 0.07)      # Cnt.c: Min. Activ enclosure of Cont
drc["poly_enclosure_contact"] = ihp_rule("Cnt_d", 0.07)        # Cnt.d: Min. GatPoly enclosure of Cont
drc["contact_poly_to_active"] = ihp_rule("Cnt_e", 0.14)        # Cnt.e: Min. Cont on GatPoly space to Activ
drc["contact_active_to_poly"] = ihp_rule("Cnt_f", 0.11)        # Cnt.f: Min. Cont on Activ space to GatPoly
# Cnt.g: Cont must be within Activ or GatPoly (enforced by enclosure rules)
drc["psd_to_cont_nsd_activ"] = ihp_rule("Cnt_g1", 0.09)        # Cnt.g1: Min. pSD space to Cont on nSD-Activ
drc["psd_overlap_cont_psd_activ"] = ihp_rule("Cnt_g2", 0.09)   # Cnt.g2: Min. pSD overlap of Cont on pSD-Activ
# Cnt.h: Cont must be covered with Metal1 (enforced by Metal1 enclosure rules)
# Cnt.j: Cont on GatPoly over Activ is not allowed (gate contacts must be outside active)

drc.add_enclosure("active",
                  layer="contact",
                  enclosure=ihp_rule("Cnt_c", 0.07))  # Cnt.c: Min. Activ enclosure of Cont

drc["active_contact_to_gate"]=0.0375      # compiler-specific contact-to-gate spacing (derived)
drc["poly_contact_to_gate"]=0.090         # compiler-specific contact-to-gate spacing (derived)

drc.add_enclosure("poly",
                  layer="contact",
                  enclosure=ihp_rule("Cnt_d", 0.07))  # Cnt.d: Min. GatPoly enclosure of Cont
drc["contact_to_gate"]=0.0375             # compiler-specific (derived)
drc["contact_to_poly"]=0.090              # compiler-specific (derived)

drc.add_layer("m1",
              width=ihp_rule("M1_a", 0.16),     # M1.a: Min. Metal1 width
              spacing=ihp_rule("M1_b", 0.18))   # M1.b: Min. Metal1 space or notch

# IHP SG13G2 Metal1 (M1 8/0) layer design rules (sourced from IHP rule deck)
drc["m1_minwidth"] = ihp_rule("M1_a", 0.16)                      # M1.a: Min. Metal1 width
drc["m1_minspace"] = ihp_rule("M1_b", 0.18)                      # M1.b: Min. Metal1 space or notch
drc["m1_enclosure_contact"] = ihp_rule("M1_c", 0.00)            # M1.c: Min. Metal1 enclosure of Cont
drc["m1_endcap_enclosure_contact"] = ihp_rule("M1_c1", 0.05)    # M1.c1: Min. endcap enclosure of Cont
drc["m1_minarea"] = ihp_rule("M1_d", 0.09)                      # M1.d: Min. Metal1 area (μm²)
drc["m1_wide_space"] = ihp_rule("M1_e", 0.22)                   # M1.e: Min. space if one line >0.3µm, parallel >1.0µm
drc["m1_wide_threshold"] = ihp_rule("M1_e_w", 0.30)            # M1.e: Width threshold
drc["m1_wide_parallel_run"] = ihp_rule("M1_e_cr", 1.00)       # M1.e: Parallel run threshold
drc["m1_verywide_space"] = ihp_rule("M1_f", 0.60)              # M1.f: Min. space if one line >10µm, parallel >10µm
drc["m1_verywide_threshold"] = ihp_rule("M1_f_w", 10.0)       # M1.f: Width threshold
drc["m1_verywide_parallel_run"] = ihp_rule("M1_f_cr", 10.0)   # M1.f: Parallel run threshold
drc["m1_bent_minwidth"] = ihp_rule("M1_g", 0.20)              # M1.g: Min. 45° bent width if length >0.5µm
drc["m1_bent_space"] = ihp_rule("M1_i", 0.22)                 # M1.i: Min. space if one line is 45° bent
drc["m1_global_density_min"] = ihp_rule("M1_j", 35.0, scale=100)  # M1.j: Min. global density (%)
drc["m1_global_density_max"] = ihp_rule("M1_k", 60.0, scale=100)  # M1.k: Max. global density (%)

drc.add_enclosure("m1",
                  layer="contact",
                  enclosure=ihp_rule("M1_c", 0),        # M1.c: Min. Metal1 enclosure of Cont (non-endcap sides)
                  extension=ihp_rule("M1_c1", 0.05))    # M1.c1: Min. Metal1 endcap enclosure of Cont
drc.add_enclosure("m1",
                  layer="via1",
                  enclosure=ihp_rule("V1_c", 0.01),     # V1.c: Min. Metal1 enclosure of Via1
                  extension=ihp_rule("V1_c1", 0.05))    # V1.c1: Min. Metal1 endcap enclosure of Via1

# IHP SG13G2 Via1 (V1 19/0) — same Vn rules apply for Via2, Via3, Via4
drc.add_layer("via1",
              width=ihp_rule("V1_a", 0.19),              # V1.a: Min. and max. Via1 width
              spacing=ihp_rule("V1_b", 0.22))            # V1.b: Min. Via1 space

drc["via1_minwidth"] = ihp_rule("V1_a", 0.19)            # V1.a
drc["via1_maxwidth"] = ihp_rule("V1_a", 0.19)            # V1.a
drc["via1_minspace"] = ihp_rule("V1_b", 0.22)            # V1.b
drc["via1_array_space"] = ihp_rule("V1_b1", 0.29)        # V1.b1: Min. space in array (>3x3, one direction)
drc["m1_enclosure_via1"] = ihp_rule("V1_c", 0.01)        # V1.c: Min. Metal1 enclosure of Via1
drc["m1_endcap_enclosure_via1"] = ihp_rule("V1_c1", 0.05) # V1.c1: Min. Metal1 endcap enclosure of Via1

# IHP SG13G2 Metal2 (M2 10/0) — Mn rules are identical for M2, M3, M4, M5
# IHP SG13G2 Metal2..Metal5 share the generic "Mn_*" rule family in the deck;
# Via2..Via4 share "Vn_*". Metal enclosure of a via = Mn_c; metal endcap
# enclosure of a via = Vn_c1.
drc.add_layer("m2",
              width=ihp_rule("Mn_a", 0.20),              # M2.a: Min. Metal2 width
              spacing=ihp_rule("Mn_b", 0.21))            # M2.b: Min. Metal2 space or notch

drc["m2_minwidth"] = ihp_rule("Mn_a", 0.20)              # M2.a
drc["m2_minspace"] = ihp_rule("Mn_b", 0.21)              # M2.b
drc["m2_enclosure_via1"] = ihp_rule("Mn_c", 0.005)       # M2.c: Min. Metal2 enclosure of Via1
drc["m2_endcap_enclosure_via1"] = ihp_rule("Vn_c1", 0.05) # M2.c1: Min. Metal2 endcap enclosure of Via1
drc["m2_minarea"] = ihp_rule("Mn_d", 0.144)              # M2.d: Min. Metal2 area (μm²)
drc["m2_wide_space"] = ihp_rule("Mn_e", 0.24)            # M2.e: min space if width >0.39µm, parallel >1.0µm
drc["m2_wide_threshold"] = ihp_rule("Mn_e_w", 0.39)      # M2.e
drc["m2_wide_parallel_run"] = ihp_rule("Mn_e_cr", 1.00)  # M2.e
drc["m2_verywide_space"] = ihp_rule("Mn_f", 0.60)        # M2.f: min space if width >10µm, parallel >10µm
drc["m2_verywide_threshold"] = ihp_rule("Mn_f_w", 10.0)  # M2.f
drc["m2_verywide_parallel_run"] = ihp_rule("Mn_f_cr", 10.0) # M2.f
drc["m2_bent_minwidth"] = ihp_rule("Mn_g", 0.24)         # M2.g: min 45° bent width if length >0.5µm
drc["m2_bent_space"] = ihp_rule("Mn_i", 0.24)            # M2.i: min space if one line is 45° bent
drc["m2_global_density_min"] = ihp_rule("Mn_j", 35.0, scale=100)  # M2.j
drc["m2_global_density_max"] = ihp_rule("Mn_k", 60.0, scale=100)  # M2.k

drc.add_enclosure("m2",
                  layer="via1",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M2.c
                  extension=ihp_rule("Vn_c1", 0.05))     # M2.c1

drc.add_enclosure("m2",
                  layer="via2",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M2.c (bottom metal enclosure of Via2)
                  extension=ihp_rule("Vn_c1", 0.05))     # M2.c1

# IHP SG13G2 Via2 (V2 29/0) — same Vn rules as Via1
drc.add_layer("via2",
              width=ihp_rule("Vn_a", 0.19),              # V2.a
              spacing=ihp_rule("Vn_b", 0.22))            # V2.b

drc["via2_minwidth"] = ihp_rule("Vn_a", 0.19)            # V2.a
drc["via2_maxwidth"] = ihp_rule("Vn_a", 0.19)            # V2.a
drc["via2_minspace"] = ihp_rule("Vn_b", 0.22)            # V2.b
drc["via2_array_space"] = ihp_rule("Vn_b1", 0.29)        # V2.b1
drc["m2_enclosure_via2"] = ihp_rule("Mn_c", 0.005)       # V2.c (same as Mn.c)
drc["m2_endcap_enclosure_via2"] = ihp_rule("Vn_c1", 0.05) # V2.c1
drc["m3_enclosure_via2"] = ihp_rule("Mn_c", 0.005)       # V2.c (top metal enclosure)

# IHP SG13G2 Metal3 (M3 30/0) — identical rules to M2
drc.add_layer("m3",
              width=ihp_rule("Mn_a", 0.20),              # M3.a
              spacing=ihp_rule("Mn_b", 0.21))            # M3.b

drc["m3_minwidth"] = ihp_rule("Mn_a", 0.20)              # M3.a
drc["m3_minspace"] = ihp_rule("Mn_b", 0.21)              # M3.b
drc["m3_enclosure_via2_bot"] = ihp_rule("Mn_c", 0.005)   # M3.c: enclosure of Via2 (M3 is top metal)
drc["m3_endcap_enclosure_via2"] = ihp_rule("Vn_c1", 0.05) # M3.c1
drc["m3_enclosure_via3_bot"] = ihp_rule("Mn_c", 0.005)   # M3.c: enclosure of Via3 (M3 is bottom metal)
drc["m3_minarea"] = ihp_rule("Mn_d", 0.144)              # M3.d
drc["m3_wide_space"] = ihp_rule("Mn_e", 0.24)            # M3.e
drc["m3_wide_threshold"] = ihp_rule("Mn_e_w", 0.39)      # M3.e
drc["m3_wide_parallel_run"] = ihp_rule("Mn_e_cr", 1.00)  # M3.e
drc["m3_verywide_space"] = ihp_rule("Mn_f", 0.60)        # M3.f
drc["m3_verywide_threshold"] = ihp_rule("Mn_f_w", 10.0)  # M3.f
drc["m3_verywide_parallel_run"] = ihp_rule("Mn_f_cr", 10.0) # M3.f
drc["m3_bent_minwidth"] = ihp_rule("Mn_g", 0.24)         # M3.g
drc["m3_bent_space"] = ihp_rule("Mn_i", 0.24)            # M3.i
drc["m3_global_density_min"] = ihp_rule("Mn_j", 35.0, scale=100)  # M3.j
drc["m3_global_density_max"] = ihp_rule("Mn_k", 60.0, scale=100)  # M3.k

drc.add_enclosure("m3",
                  layer="via2",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M3.c
                  extension=ihp_rule("Vn_c1", 0.05))     # M3.c1

drc.add_enclosure("m3",
                  layer="via3",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M3.c
                  extension=ihp_rule("Vn_c1", 0.05))     # M3.c1

# Metal minimum-area keys consumed by the contact generator (compiler/base/contact.py).
# add_layer() above defaults these "minarea_<layer>" keys to 0, which disables the
# contact min-area expansion. Source the real Mn.d values from the deck so isolated
# via landings (e.g. supply via stacks) are grown to meet the metal min-area rule.
drc["minarea_m1"] = ihp_rule("M1_d", 0.09)               # M1.d: Min. Metal1 area (μm²)
drc["minarea_m2"] = ihp_rule("Mn_d", 0.144)              # M2.d: Min. Metal2 area (μm²)
drc["minarea_m3"] = ihp_rule("Mn_d", 0.144)              # M3.d: Min. Metal3 area (μm²)
# NOTE: minarea_m4 / minarea_m5 are sourced *after* their add_layer() calls
# below (lines ~753 / ~797). add_layer("m4"/"m5") runs after this point and
# re-defaults "minarea_<layer>" to 0, so setting them here would be clobbered —
# which is exactly what silently disabled the M4.d/M5.d min-area growth (isolated
# m3->m4 via landings stayed at the bare 0.20x0.29 via enclosure). m1/m2/m3 are
# safe here only because their add_layer() calls precede this block.

# IHP SG13G2 Via3 (V3 49/0) — same Vn rules
drc.add_layer("via3",
              width=ihp_rule("Vn_a", 0.19),              # V3.a
              spacing=ihp_rule("Vn_b", 0.22))            # V3.b

drc["via3_minwidth"] = ihp_rule("Vn_a", 0.19)            # V3.a
drc["via3_maxwidth"] = ihp_rule("Vn_a", 0.19)            # V3.a
drc["via3_minspace"] = ihp_rule("Vn_b", 0.22)            # V3.b
drc["via3_array_space"] = ihp_rule("Vn_b1", 0.29)        # V3.b1
drc["m3_enclosure_via3"] = ihp_rule("Mn_c", 0.005)       # V3.c
drc["m3_endcap_enclosure_via3"] = ihp_rule("Vn_c1", 0.05) # V3.c1
drc["m4_enclosure_via3"] = ihp_rule("Mn_c", 0.005)       # V3.c (top metal)

# IHP SG13G2 Metal4 (M4 50/0) — identical rules to M2/M3
drc.add_layer("m4",
              width=ihp_rule("Mn_a", 0.20),              # M4.a
              spacing=ihp_rule("Mn_b", 0.21))            # M4.b

drc["m4_minwidth"] = ihp_rule("Mn_a", 0.20)              # M4.a
drc["m4_minspace"] = ihp_rule("Mn_b", 0.21)              # M4.b
drc["m4_enclosure_via3_bot"] = ihp_rule("Mn_c", 0.005)   # M4.c
drc["m4_endcap_enclosure_via3"] = ihp_rule("Vn_c1", 0.05) # M4.c1
drc["m4_enclosure_via4_bot"] = ihp_rule("Mn_c", 0.005)   # M4.c
drc["m4_minarea"] = ihp_rule("Mn_d", 0.144)              # M4.d
# OpenRAM-convention key consumed by add_via_stack_center / add_min_area_rect_center.
# Set here (after add_layer("m4")) so it is not reset to 0 -> enables M4.d growth.
drc["minarea_m4"] = ihp_rule("Mn_d", 0.144)              # M4.d
drc["m4_wide_space"] = ihp_rule("Mn_e", 0.24)            # M4.e
drc["m4_wide_threshold"] = ihp_rule("Mn_e_w", 0.39)      # M4.e
drc["m4_wide_parallel_run"] = ihp_rule("Mn_e_cr", 1.00)  # M4.e
drc["m4_verywide_space"] = ihp_rule("Mn_f", 0.60)        # M4.f
drc["m4_verywide_threshold"] = ihp_rule("Mn_f_w", 10.0)  # M4.f
drc["m4_verywide_parallel_run"] = ihp_rule("Mn_f_cr", 10.0) # M4.f
drc["m4_bent_minwidth"] = ihp_rule("Mn_g", 0.24)         # M4.g
drc["m4_bent_space"] = ihp_rule("Mn_i", 0.24)            # M4.i
drc["m4_global_density_min"] = ihp_rule("Mn_j", 35.0, scale=100)  # M4.j
drc["m4_global_density_max"] = ihp_rule("Mn_k", 60.0, scale=100)  # M4.k

drc.add_enclosure("m4",
                  layer="via3",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M4.c
                  extension=ihp_rule("Vn_c1", 0.05))     # M4.c1

drc.add_enclosure("m4",
                  layer="via4",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M4.c
                  extension=ihp_rule("Vn_c1", 0.05))     # M4.c1

# IHP SG13G2 Via4 (V4 66/0) — same Vn rules
drc.add_layer("via4",
              width=ihp_rule("Vn_a", 0.19),              # V4.a
              spacing=ihp_rule("Vn_b", 0.22))            # V4.b

drc["via4_minwidth"] = ihp_rule("Vn_a", 0.19)            # V4.a
drc["via4_maxwidth"] = ihp_rule("Vn_a", 0.19)            # V4.a
drc["via4_minspace"] = ihp_rule("Vn_b", 0.22)            # V4.b
drc["via4_array_space"] = ihp_rule("Vn_b1", 0.29)        # V4.b1
drc["m4_enclosure_via4"] = ihp_rule("Mn_c", 0.005)       # V4.c
drc["m4_endcap_enclosure_via4"] = ihp_rule("Vn_c1", 0.05) # V4.c1
drc["m5_enclosure_via4"] = ihp_rule("Mn_c", 0.005)       # V4.c (top metal)

# IHP SG13G2 Metal5 (M5 67/0) — identical rules to M2/M3/M4
drc.add_layer("m5",
              width=ihp_rule("Mn_a", 0.20),              # M5.a
              spacing=ihp_rule("Mn_b", 0.21))            # M5.b

drc["m5_minwidth"] = ihp_rule("Mn_a", 0.20)              # M5.a
drc["m5_minspace"] = ihp_rule("Mn_b", 0.21)              # M5.b
drc["m5_enclosure_via4_bot"] = ihp_rule("Mn_c", 0.005)   # M5.c
drc["m5_endcap_enclosure_via4"] = ihp_rule("Vn_c1", 0.05) # M5.c1
drc["m5_minarea"] = ihp_rule("Mn_d", 0.144)              # M5.d
# OpenRAM-convention key (see minarea_m4 note above); set after add_layer("m5").
drc["minarea_m5"] = ihp_rule("Mn_d", 0.144)              # M5.d
drc["m5_wide_space"] = ihp_rule("Mn_e", 0.24)            # M5.e
drc["m5_wide_threshold"] = ihp_rule("Mn_e_w", 0.39)      # M5.e
drc["m5_wide_parallel_run"] = ihp_rule("Mn_e_cr", 1.00)  # M5.e
drc["m5_verywide_space"] = ihp_rule("Mn_f", 0.60)        # M5.f
drc["m5_verywide_threshold"] = ihp_rule("Mn_f_w", 10.0)  # M5.f
drc["m5_verywide_parallel_run"] = ihp_rule("Mn_f_cr", 10.0) # M5.f
drc["m5_bent_minwidth"] = ihp_rule("Mn_g", 0.24)         # M5.g
drc["m5_bent_space"] = ihp_rule("Mn_i", 0.24)            # M5.i
drc["m5_global_density_min"] = ihp_rule("Mn_j", 35.0, scale=100)  # M5.j
drc["m5_global_density_max"] = ihp_rule("Mn_k", 60.0, scale=100)  # M5.k

drc.add_enclosure("m5",
                  layer="via4",
                  enclosure=ihp_rule("Mn_c", 0.005),     # M5.c
                  extension=ihp_rule("Vn_c1", 0.05))     # M5.c1

###################################################
# Spice Simulation Parameters
###################################################

#spice info
spice = {}
spice["nmos"] = "sg13_lv_nmos"
spice["pmos"] = "sg13_lv_pmos"

# This is a map of corners to model files
# (SPICE_MODEL_DIR defaults to the PDK's ngspice/models, see ../__init__.py)
SPICE_MODEL_DIR=os.environ.get("SPICE_MODEL_DIR")
spice["fet_libraries"] = {"TT": [[SPICE_MODEL_DIR + "/cornerMOSlv.lib", "mos_tt"]]}
# The IHP MOS models are PSP103 compact models, which ngspice loads as OSDI plugins
_IHP_OSDI_DIR = os.path.join(os.environ.get("IHP_PDK_ROOT") or os.environ.get("PDK_ROOT")
                             or os.path.expanduser("~/IHP-Open-PDK"),
                             "ihp-sg13g2", "libs.tech", "ngspice", "osdi")
spice["ngspice_init"] = ["osdi '{}'".format(os.path.join(_IHP_OSDI_DIR, f))
                         for f in ("psp103.osdi", "psp103_nqs.osdi")]

#spice stimulus related variables
spice["feasible_period"] = 10        # estimated feasible period in ns
spice["supply_voltages"] = [1.2]     # Supply voltage corners in [Volts]
spice["nom_supply_voltage"] = 1.2    # Nominal supply voltage in [Volts]
spice["rise_time"] = 0.005           # rise time in [Nano-seconds]
spice["fall_time"] = 0.005           # fall time in [Nano-seconds]
spice["temperatures"] = [25]         # Temperature corners (celcius)
spice["nom_temperature"] = 25        # Nominal temperature (celcius)

# analytical delay parameters
spice["nom_threshold"] = 0.4     # Typical Threshold voltage in Volts
spice["wire_unit_r"] = 0.1       # Unit wire resistance in ohms/square
spice["wire_unit_c"] = 2e-16     # Unit wire capacitance in F/um^2 (= 0.2 fF/um^2)
spice["min_tx_drain_c"] = 0.7    # Minimum transistor drain capacitance in ff
spice["min_tx_gate_c"] = 0.5     # Minimum transistor gate capacitance in ff
spice["dff_setup"] = 9           # DFF setup time in ps
spice["dff_hold"] = 1            # DFF hold time in ps
spice["dff_in_cap"] = 0.9        # Input capacitance (D) [Femto-farad]
spice["dff_out_cap"] = 2         # Output capacitance (Q) [Femto-farad]

# analytical power parameters, many values are temporary
spice["bitcell_leakage"] = 1     # Leakage power of a single bitcell in nW
spice["inv_leakage"] = 1         # Leakage power of inverter in nW
spice["nand2_leakage"] = 1       # Leakage power of 2-input nand in nW
spice["nand3_leakage"] = 1       # Leakage power of 3-input nand in nW
spice["nand4_leakage"] = 1       # Leakage power of 4-input nand in nW
spice["nor2_leakage"] = 1        # Leakage power of 2-input nor in nW
spice["dff_leakage"] = 1         # Leakage power of flop in nW

spice["default_event_frequency"] = 100     # Default event activity of every gate. MHz

# Spice values for analytical delay calculations
spice["wire_c_per_um"] = spice["wire_unit_c"]*drc["minwidth_m2"] # Unit c by m2 width, F/um units
spice["wire_r_per_um"] = spice["wire_unit_r"]/drc["minwidth_m2"] # Unit r per m2 width, Ohms/um units

# Parameters related to sense amp enable timing and delay chain/RBL sizing
parameter["le_tau"] = 2.25                  # In pico-seconds.
parameter["cap_relative_per_ff"] = 7.5      # Units of Relative Capacitance/ Femto-Farad
parameter["dff_clk_cin"] = 30.6             # relative capacitance
parameter["6tcell_wl_cin"] = 3              # relative capacitance
parameter["min_inv_para_delay"] = 2.4       # Tau delay units
parameter["sa_en_pmos_size"] = 0.72         # micro-meters
parameter["sa_en_nmos_size"] = 0.27         # micro-meters
parameter["sa_inv_pmos_size"] = 0.54        # micro-meters
parameter["sa_inv_nmos_size"] = 0.27        # micro-meters
parameter["bitcell_drain_cap"] = 0.1        # In Femto-Farad, approximation of drain capacitance

###################################################
# Technology Tool Preferences
###################################################

drc_name = "klayout"
lvs_name = "klayout"
pex_name = "klayout"

blackbox_bitcell = False
