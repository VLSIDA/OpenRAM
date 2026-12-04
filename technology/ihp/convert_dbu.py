"""
Convert all GDS files in gds_lib/ from 0.005 um/dbu to 0.001 um/dbu.
Multiplies all integer coordinates by 5 so physical dimensions are preserved.
Backs up originals as <file>.gds.bak_005 before overwriting.
"""
import pya
import os
import shutil

GDS_DIR = os.path.join(os.path.dirname(__file__), "gds_lib")
OLD_DBU = 0.005
NEW_DBU = 0.001
SCALE   = int(round(OLD_DBU / NEW_DBU))   # = 5

scale_trans = pya.ICplxTrans(SCALE)        # integer-space: multiply all coords by 5

converted = []
skipped   = []

for fname in sorted(os.listdir(GDS_DIR)):
    if not fname.endswith(".gds"):
        continue
    fpath = os.path.join(GDS_DIR, fname)

    layout = pya.Layout()
    layout.read(fpath)

    if abs(layout.dbu - OLD_DBU) > 1e-7:
        skipped.append((fname, layout.dbu))
        continue

    # Scale every shape and every instance placement in every cell
    for cell in layout.each_cell():
        for li in layout.layer_indices():
            cell.shapes(li).transform(scale_trans)
        for inst in cell.each_inst():
            inst.transform(scale_trans)

    layout.dbu = NEW_DBU

    backup = fpath + ".bak_005"
    if not os.path.exists(backup):
        shutil.copy2(fpath, backup)

    layout.write(fpath)
    converted.append(fname)

print("\n=== DBU conversion: 0.005 -> 0.001 ===")
for f in converted:
    print(f"  converted : {f}")
for f, d in skipped:
    print(f"  skipped   : {f}  (dbu={d:.4f}, not {OLD_DBU})")
print(f"\nTotal converted: {len(converted)}, skipped: {len(skipped)}")
