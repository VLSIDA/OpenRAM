"""Export a cell to the OpenRAM IHP library (technology/ihp/{gds_lib,lvs_lib,sp_lib}).

    klayout -b -r lib/export_openram.py -rd cell=<cell>

The target is the technology directory this cells/ directory sits in.


The GDS is flattened into one cell (OpenRAM reads library cells as single structures) and
the PCells' internal annotation is dropped: pin boxes without a net label (x/2), and the
device marker texts (63/0, 51/0). The cell's own pins (x/2 box + x/25 label) are kept.
"""
import os
import shutil

import pya

cell = cell  # noqa: F821  (-rd cell=...)
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, "..")
lib = os.path.abspath(os.path.join(root, ".."))     # technology/ihp

ly = pya.Layout()
ly.read(os.path.join(root, cell, "klayout", cell + ".gds"))
top = ly.cell(cell)
top.flatten(-1, True)
for li in ly.layer_indexes():
    info = ly.get_info(li)
    if (info.layer, info.datatype) in ((63, 0), (51, 0)):
        top.shapes(li).clear()
    elif info.datatype == 2:
        texts = ly.find_layer(info.layer, 25)
        labels = pya.Region() if texts is None else \
            pya.Region([pya.Box(t.text.trans.disp, t.text.trans.disp).enlarged(1, 1)
                        for t in top.shapes(texts).each() if t.is_text()])
        keep = pya.Region(top.shapes(li)).interacting(labels)
        top.shapes(li).clear()
        top.shapes(li).insert(keep)
ly.write(os.path.join(lib, "gds_lib", cell + ".gds"))
shutil.copy(os.path.join(root, cell, "xschem", cell + ".lvs.spice"),
            os.path.join(lib, "lvs_lib", cell + ".sp"))
shutil.copy(os.path.join(root, cell, "xschem", cell + ".spice"),
            os.path.join(lib, "sp_lib", cell + ".sp"))
print("exported", cell, "to", os.path.normpath(lib))
