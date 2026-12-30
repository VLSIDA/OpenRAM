#!/usr/bin/env python3
# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
import sys, os
import unittest
from testutils import *

import openram
from openram import debug
from openram.sram_factory import factory
from openram import OPTS

test_output = "rise_delay" # if the test case takes too long you could also use "leakage_power"

# @unittest.skip("SKIPPING 21_gaussian_process_delay_test")
class gaussian_process_delay_test(openram_test):
    """ Compare the accuracy of the statistical model (Gaussian Process) with a spice simulation using a nested cross validation. """

    def runTest(self):
        config_file = "{}/tests/configs/config".format(os.getenv("OPENRAM_HOME"))
        openram.init_openram(config_file, is_unit_test=True)

        # this test should only be executed if there is sim_data available
        # (see technology/<tech_name>/sim_data/sim_data.csv)
        from openram.characterizer.regression_model import data_path
        if not os.path.isfile(data_path):
            openram.end_openram()
            self.skipTest("{0} has no simulation data at {1}".format(OPTS.tech_name, data_path))

        OPTS.netlist_only = True

        from openram.characterizer import gaussian_process
        from openram import sram_config
        if OPTS.tech_name == "sky130":
            num_spare_rows = 1
            num_spare_cols = 1
        else:
            num_spare_rows = 0
            num_spare_cols = 0

        word_size = 1
        num_words = 16
        num_banks = 1
        c = sram_config(word_size=word_size,
                        num_words=num_words,
                        num_banks=num_banks,
                        num_spare_cols=num_spare_cols,
                        num_spare_rows=num_spare_rows)
        c.words_per_row=1
        c.recompute_sizes()
        debug.info(1, "Testing accuracy of Gaussian Process' timing for sample {0} bit, {1} words SRAM with {2} bank with a nested cross validation".format(word_size, num_words, num_banks))
        s = factory.create(module_type="sram", sram_config=c)

        tempspice = OPTS.openram_temp + "temp.sp"
        s.sp_write(tempspice)

        corner = (OPTS.process_corners[0], OPTS.supply_voltages[0], OPTS.temperatures[0])

        m = gaussian_process(s.s, tempspice, corner)
        # candidate grid per inner fold: 4 kernels * 5 sigma_n bounds = 20 candidates per inner fold
        # number of inner fits per outer fold: 20 candidates * n_splits_inner = 60 inner fits per outer fold
        # total number of inner fits: 60 inner fits per outer fold * n_splits = 180 inner fits
        # total number of outer fits: n_splits = 3
        # total number of fits: total number of inner fits + total number of outer fits = 183 fits
        error_relative = m.nested_cross_validation([test_output],
                                                   n_splits=3,
                                                   n_splits_inner=3,
                                                   n_restarts_optimizer_outer=0,
                                                   n_restarts_optimizer_inner=0,
                                                   scoring="relative_error_original")[test_output]
        error_requirement = 0.15
        debug.info(1, "Relative error {0}, required at most {1} (for {2})".format(error_relative,
                                                                                  error_requirement,
                                                                                  test_output))
        self.assertTrue(error_relative <= error_requirement)

        # test also the accuracy of the non-nested cross_validation
        only_test = ['rise_delay']
        scores = m.cross_validation(only_test)
        accuracy_requirement = 0.75
        self.assertTrue(scores['rise_delay'] >= accuracy_requirement)

        openram.end_openram()


# run the test from the command line
if __name__ == "__main__":
    (OPTS, args) = openram.parse_args()
    del sys.argv[1:]
    header(__file__, OPTS.tech_name)
    unittest.main(testRunner=debugTestRunner())
