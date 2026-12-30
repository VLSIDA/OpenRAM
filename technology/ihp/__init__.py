# See LICENSE for licensing information.
#
# Copyright (c) 2024 IHP SG13G2 Technology Port
#
"""
This is the IHP SG13G2 (130nm BiCMOS) technology module.
"""

import sys
import os
from openram import debug

TECHNOLOGY = "ihp"

###########################
# OpenRAM Paths

try:
    DRCLVS_HOME = os.path.abspath(os.environ.get("DRCLVS_HOME"))
except:
    DRCLVS_HOME = "{0}/tech".format(os.path.dirname(__file__))

os.environ["DRCLVS_HOME"] = DRCLVS_HOME

# SPICE models come straight from the PDK (same resolution as tech.py/klayout.py);
# a pre-set SPICE_MODEL_DIR overrides that.
IHP_PDK_ROOT = (os.environ.get("IHP_PDK_ROOT")
                or os.environ.get("PDK_ROOT")
                or os.path.expanduser("~/IHP-Open-PDK"))
os.environ.setdefault("SPICE_MODEL_DIR",
                      os.path.join(IHP_PDK_ROOT, "ihp-sg13g2", "libs.tech", "ngspice", "models"))
