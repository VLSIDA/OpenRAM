# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California
# All rights reserved.
#
"""Helpers for detecting optional devices in the installed sky130A PDK."""

import os
import re

NARROW_NMOS_MODEL = "sky130_fd_pr__special_nfet_01v8"
NARROW_NMOS_MAX_WIDTH = 0.42


def pdk_has_device(device_name, pdk_root=None):
    """
    Return True if the installed sky130A magic techfile defines an extraction
    rule for device_name.
    """
    if pdk_root is None:
        pdk_root = os.environ.get("PDK_ROOT")
    if not pdk_root:
        return False

    magic_tech = os.path.join(pdk_root, "sky130A", "libs.tech", "magic", "sky130A.tech")
    if not os.path.isfile(magic_tech):
        return False

    pattern = re.compile(r"^\s*device\s+\S+\s+" + re.escape(device_name) + r"\b")
    with open(magic_tech, "r", encoding="utf-8", errors="ignore") as tech_file:
        return any(pattern.match(line) for line in tech_file)


def configure_narrow_models(spice_dict, pdk_root=None, use_klayout=False):
    """
    Declare the narrow NMOS model only when the active extractor and installed
    sky130A PDK provide sky130_fd_pr__special_nfet_01v8.
    """
    if not use_klayout and pdk_has_device(NARROW_NMOS_MODEL, pdk_root=pdk_root):
        spice_dict["nmos_narrow"] = NARROW_NMOS_MODEL
        spice_dict["nmos_narrow_max_width"] = NARROW_NMOS_MAX_WIDTH
    else:
        spice_dict.pop("nmos_narrow", None)
        spice_dict.pop("nmos_narrow_max_width", None)
