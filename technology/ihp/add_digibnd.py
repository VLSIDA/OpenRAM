"""
add_digibnd.py — Add DigiBnd (layer 16/0) boundary rectangle to all GDS cells in gds_lib.

OpenRAM reads cell dimensions from the 'boundary' layer (DigiBnd.drawing = 16/0).
This script adds the bounding-box rectangle on that layer if it is missing or ambiguous.

Usage:
    python3 add_digibnd.py
"""

import os
import klayout.db as pya

GDS_DIR = os.path.join(os.path.dirname(__file__), "gds_lib")
LAYER   = 16
DTYPE   = 0

for fname in sorted(os.listdir(GDS_DIR)):
    if not fname.endswith(".gds"):
        continue
    fpath = os.path.join(GDS_DIR, fname)
    layout = pya.Layout()
    layout.read(fpath)

    tops = layout.top_cells()
    if len(tops) != 1:
        print(f"SKIP  {fname}: expected 1 top cell, found {len(tops)}")
        continue

    cell = tops[0]
    li = layout.layer(LAYER, DTYPE)

    existing = list(cell.each_shape(li))
    if len(existing) == 1:
        b = existing[0].bbox()
        print(f"OK    {fname}/{cell.name}: boundary already present {b}")
        continue
    elif len(existing) > 1:
        # Remove all duplicates and replace with single cell bbox
        cell.clear(li)
        print(f"FIX   {fname}/{cell.name}: removed {len(existing)} duplicate boundaries")

    # Compute bbox from all other layers (exclude the boundary layer itself)
    bbox = pya.Box()
    for li2 in layout.layer_indices():
        if li2 == li:
            continue
        for shape in cell.each_shape(li2):
            bbox += shape.bbox()
    # Also include instance bboxes
    for inst in cell.each_inst():
        bbox += inst.bbox()

    if bbox.empty():
        print(f"SKIP  {fname}/{cell.name}: empty bounding box — skipping")
        continue

    cell.shapes(li).insert(pya.Box(bbox))
    layout.write(fpath)
    print(f"ADDED {fname}/{cell.name}: DigiBnd = {bbox}  (dbu={layout.dbu})")

print("\nDone.")
