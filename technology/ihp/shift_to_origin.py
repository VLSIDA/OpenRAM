import pya
import os

# gds_lib next to this script, wherever the repo is checked out
GDS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gds_lib")

if not os.path.isdir(GDS_DIR):
    raise SystemExit(
        "ERROR: gds_lib directory not found at '{0}'.\n"
        "ACTION REQUIRED: this script must stay in OpenRAM/technology/ihp/ next to "
        "gds_lib/. If you moved or copied it elsewhere, run it from its original "
        "location, e.g.:\n"
        "    klayout -b -r OpenRAM/technology/ihp/shift_to_origin.py".format(GDS_DIR))

print("=== Shifting cells to (0,0) ===")
for fname in sorted(os.listdir(GDS_DIR)):
    if not fname.endswith(".gds"):
        continue
    fpath = os.path.join(GDS_DIR, fname)

    layout = pya.Layout()
    layout.read(fpath)
    top = layout.top_cell()

    li = layout.find_layer(16, 0)
    if li is None:
        print(f"Skipping {fname}, no (16,0) layer found.")
        continue

    bbox = None
    for s in top.shapes(li):
        if s.is_box() or s.is_polygon():
            bbox = s.bbox()
            break

    if bbox is None:
        print(f"Skipping {fname}, no shapes on (16,0).")
        continue

    if bbox.left == 0 and bbox.bottom == 0:
        print(f"{fname} already at origin.")
        continue

    dx = -bbox.left
    dy = -bbox.bottom

    print(f"Shifting {fname:20s} by dX={dx*layout.dbu:+.3f} um, dY={dy*layout.dbu:+.3f} um")

    # Shift all shapes and instances in the top cell
    trans = pya.Trans(dx, dy)
    
    for layer_idx in layout.layer_indices():
        top.shapes(layer_idx).transform(trans)
    
    for inst in top.each_inst():
        inst.transform(trans)

    layout.write(fpath)
print("Done.")
