#!/usr/bin/env python3
# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
import sys, os, re, math
import unittest
from testutils import *

import openram
from openram import debug
from openram import OPTS


#@unittest.skip("SKIPPING 23_lib_sram_gaussian_process_test")
class lib_sram_gaussian_process_test(openram_test):

    def runTest(self):
        config_file = "{}/tests/configs/config".format(os.getenv("OPENRAM_HOME"))
        openram.init_openram(config_file, is_unit_test=True)

        # this test should only be executed if there is sim_data available
        # (see technology/<tech_name>/sim_data/sim_data.csv)
        from openram.characterizer.regression_model import data_path
        if not os.path.isfile(data_path):
            openram.end_openram()
            self.skipTest("{0} has no simulation data at {1}".format(OPTS.tech_name, data_path))

        OPTS.nominal_corner_only = False
        OPTS.netlist_only = True
        OPTS.model_name = "gaussian_process"

        if OPTS.tech_name == "sky130":
            num_spare_rows = 1
            num_spare_cols = 1
        else:
            num_spare_rows = 0
            num_spare_cols = 0

        from openram.characterizer import lib
        from openram import sram
        from openram import sram_config
        c = sram_config(word_size=2,
                        num_words=16,
                        num_banks=1,
                        num_spare_cols=num_spare_cols,
                        num_spare_rows=num_spare_rows)
        c.words_per_row=1
        c.recompute_sizes()
        debug.info(1, "Testing statistical timing with a Gaussian Process (analytical_delay = True) for sample 2 bit, 16 words SRAM with 1 bank")

        # This doesn't have to use the factory since worst case
        # it will just replace the top-level module of the same name
        s = sram(c, "sram_2_16_1_{0}".format(OPTS.tech_name))
        tempspice = OPTS.openram_temp + "temp.sp"
        s.sp_write(tempspice)

        lib(out_dir=OPTS.openram_temp, sram=s.s, sp_file=tempspice, use_model=True)

        # get all of the .lib files generated
        files = os.listdir(OPTS.openram_temp)
        nametest = re.compile(r"\.lib$", re.IGNORECASE) # r"..." removes SyntaxWarning
        lib_files = list(filter(nametest.search, files))
        self.assertTrue(len(lib_files) > 0)

        # the golden data of the analytical models cannot be reused, since a word size of two
        # is below the training range of the data, so the model extrapolates and reports a
        # large standard deviation instead
        # -> golden data = generated reference data to be able to tell whether the newly
        #                  generated prediction still matches the reference
        # -> golden data acts as test data
        # -> this test only checks that the generated data is finite and non-negative
        # -> the accuracy is checked by the test 21_gaussian_process_delay_test.py
        for filename in lib_files:
            libname = "{0}/{1}".format(OPTS.openram_temp, filename)
            with open(libname) as lib_file:
                text = lib_file.read()
            values = [float(value) for value in re.findall(r"-?\d+\.\d+(?:[eE][-+]?\d+)?", text)]
            self.assertTrue(len(values) > 0)
            for value in values:
                self.assertTrue(math.isfinite(value))
                self.assertTrue(value >= 0.0)

        openram.end_openram()


# run the test from the command line
if __name__ == "__main__":
    (OPTS, args) = openram.parse_args()
    del sys.argv[1:]
    header(__file__, OPTS.tech_name)
    unittest.main(testRunner=debugTestRunner())
