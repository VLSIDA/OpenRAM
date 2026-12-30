#!/usr/bin/env python3
# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
"""Verify gen_stimulus.py for non-power-of-2 sizes with and without spare rows."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import openram
from openram import OPTS
from testutils import openram_test, header, debugTestRunner


class gen_stimulus_test(openram_test):

    def runTest(self):
        config_file = "{}/tests/configs/config".format(os.getenv("OPENRAM_HOME"))
        openram.init_openram(config_file, is_unit_test=True)
        self.addCleanup(openram.end_openram)

        script = os.path.join(os.environ["OPENRAM_HOME"], "gen_stimulus.py")
        spare_cols = 1 if OPTS.tech_name == "sky130" else 0

        cases = (
            (0, spare_cols, "10111"),
            (1, max(spare_cols, 1), "01111"),
        )

        for num_spare_rows, num_spare_cols, expected_probe in cases:
            with self.subTest(tech=OPTS.tech_name, num_spare_rows=num_spare_rows):
                with tempfile.TemporaryDirectory() as tmpdir:
                    out_dir = Path(tmpdir) / "out"
                    tmp_work = Path(tmpdir) / "tmp"
                    out_dir.mkdir()
                    tmp_work.mkdir()

                    cfg_path = Path(tmpdir) / "stim_cfg.py"
                    cfg_path.write_text(
                        "\n".join([
                            "word_size = 2",
                            "num_words = 24",
                            "num_banks = 1",
                            "words_per_row = 1",
                            "num_spare_rows = {}".format(num_spare_rows),
                            "num_spare_cols = {}".format(num_spare_cols),
                            'tech_name = "{}"'.format(OPTS.tech_name),
                            "netlist_only = True",
                            "check_lvsdrc = False",
                            "nominal_corner_only = True",
                            "use_nix = False",
                            'output_name = "sram_stim_{}"'.format(num_spare_rows),
                        ]) + "\n",
                        encoding="utf-8",
                    )

                    env = dict(os.environ)
                    env["OPENRAM_TMP"] = str(tmp_work)
                    cmd = [
                        sys.executable,
                        script,
                        "-t",
                        OPTS.tech_name,
                    ]
                    if getattr(OPTS, "tech_file", ""):
                        cmd.extend(["-f", OPTS.tech_file])
                    cmd.extend([
                        "-n",
                        "-p",
                        str(out_dir),
                        str(cfg_path),
                        "10.0",
                        "5.0",
                        "0.1",
                    ])
                    proc = subprocess.run(
                        cmd,
                        cwd=tmpdir,
                        env=env,
                        capture_output=True,
                        text=True,
                    )
                    self.assertEqual(
                        proc.returncode,
                        0,
                        msg="gen_stimulus.py failed:\n{}\n{}".format(proc.stdout,
                                                                     proc.stderr),
                    )

                    stim_file = out_dir / "delay_stim.sp"
                    meas_file = out_dir / "delay_meas.sp"
                    sram_file = out_dir / "sram.sp"
                    self.assertTrue(stim_file.is_file())
                    self.assertTrue(meas_file.is_file())
                    self.assertTrue(sram_file.is_file())

                    stim_text = stim_file.read_text(encoding="utf-8")
                    meas_text = meas_file.read_text(encoding="utf-8")
                    self.assertIn(
                        "* Delay stimulus for period of 10.0n load=5.0fF slew=0.1ns",
                        stim_text,
                    )
                    self.assertIn("a{}_b1_".format(expected_probe).lower(),
                                  meas_text.lower())
                    self.assertNotIn("a11111_b1_", meas_text.lower())


if __name__ == "__main__":
    (OPTS, args) = openram.parse_args()
    del sys.argv[1:]
    header(__file__, OPTS.tech_name)
    unittest.main(testRunner=debugTestRunner())
