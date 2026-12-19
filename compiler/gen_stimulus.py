#!/usr/bin/env python3
# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
"""
This script will generate a stimulus file for a given period, load, and slew input
for the given dimension SRAM. It is useful for debugging after an SRAM has been
created without re-running the entire process. Right now, it assumes the nominal
corner, but should probably be extended.
"""

import os
import sys

OPENRAM_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if OPENRAM_ROOT not in sys.path:
    sys.path.insert(0, OPENRAM_ROOT)
if "OPENRAM_HOME" not in os.environ:
    os.environ["OPENRAM_HOME"] = os.path.join(OPENRAM_ROOT, "compiler")

from common import make_openram_package
make_openram_package()
import openram

(OPTS, args) = openram.parse_args()

# Override the usage
USAGE = "Usage: {} [options] <config file> <period in ns> <load in fF> <slew in ns>\nUse -h for help.\n".format(__file__)

# Check that we are left with a single configuration file and stimulus parameters.
if len(args) != 4:
    print(USAGE)
    sys.exit(2)


# We need to get the:
# config file
config_file = args[0]
# period
period = float(args[1])
# load
load = float(args[2])
# slew
slew = float(args[3])

OPTS.netlist_only = True
OPTS.check_lvsdrc = False
openram.init_openram(config_file=config_file, is_unit_test=False)
OPTS.netlist_only = True
OPTS.check_lvsdrc = False

from openram import sram_config
c = sram_config(word_size=OPTS.word_size,
                num_words=OPTS.num_words,
                write_size=OPTS.write_size,
                num_banks=OPTS.num_banks,
                words_per_row=OPTS.words_per_row,
                num_spare_rows=OPTS.num_spare_rows,
                num_spare_cols=OPTS.num_spare_cols)

# Put the temp output in the output path since it is what we want to generate!
old_openram_temp = OPTS.openram_temp
OPTS.openram_temp = OPTS.output_path

from openram import sram
s = sram(name=OPTS.output_name, sram_config=c)
spname = os.path.join(OPTS.output_path, s.s.name + ".sp")
s.sp_write(spname)

from openram.characterizer import delay, get_probe_address
from openram import tech
# Set up the delay and set to the nominal corner
d = delay(s.s,
          spname,
          ("TT", tech.spice["nom_supply_voltage"], tech.spice["nom_temperature"]),
          output_path=OPTS.output_path)
# Set the probe address/bit
probe_address = get_probe_address(s.s)
probe_data = s.s.word_size - 1
d.analysis_init(probe_address, probe_data)
# Set the period
d.period = period
# Set the load of outputs and slew of inputs
d.set_load_slew(load, slew)
d.targ_read_ports.extend(s.s.read_ports)
d.targ_write_ports = [s.s.write_ports[0]]

d.write_delay_stimulus()

# Output info about this run
openram.report_status()
print("Output files are:\n{0}delay_stim.sp\n{0}delay_meas.sp\n{0}sram.sp\n{0}trimmed.sp".format(OPTS.output_path))
OPTS.openram_temp = old_openram_temp
if old_openram_temp != OPTS.output_path:
    # Delete temp files, remove the dir, etc.
    openram.end_openram()
