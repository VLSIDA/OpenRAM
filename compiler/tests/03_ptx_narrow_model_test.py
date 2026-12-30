#!/usr/bin/env python3
# See LICENSE for licensing information.
#
# Copyright (c) 2016-2024 Regents of the University of California and The Board
# of Regents for the Oklahoma Agricultural and Mechanical College
# (acting for and on behalf of Oklahoma State University)
# All rights reserved.
#
"""Verify conditional narrow NMOS model detection and ptx netlist naming."""

import importlib
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import openram
from openram import OPTS
from openram.sram_factory import factory
from testutils import openram_test, header, debugTestRunner


WITH_SPECIAL_NFET_TECH = """\
extract
 style ngspice(si)
 variants (),(si)
 device msubcircuit sky130_fd_pr__nfet_01v8 nfet,scnfet \\
     *ndiff,ndiffres *ndiff,ndiffres pwell,space/w error \\
     w>=0.42 l=l w=w a1=as p1=ps a2=ad p2=pd
 device msubcircuit sky130_fd_pr__special_nfet_01v8 scnfet \\
     *ndiff,ndiffres *ndiff,ndiffres pwell,space/w error \\
     w<0.42 l=l w=w a1=as p1=ps a2=ad p2=pd
end
"""

WITHOUT_SPECIAL_NFET_TECH = """\
extract
 style ngspice(si)
 variants (),(si)
 device msubcircuit sky130_fd_pr__nfet_01v8 nfet,scnfet \\
     *ndiff,ndiffres *ndiff,ndiffres pwell,space/w error \\
     l=l w=w a1=as p1=ps a2=ad p2=pd
end
"""

COMMENTED_SPECIAL_NFET_TECH = """\
extract
 # device msubcircuit sky130_fd_pr__special_nfet_01v8 scnfet
 device msubcircuit sky130_fd_pr__nfet_01v8 nfet,scnfet \\
     *ndiff,ndiffres *ndiff,ndiffres pwell,space/w error \\
     l=l w=w a1=as p1=ps a2=ad p2=pd
end
"""


def _load_sky130_pdk_helper():
    pdk_path = (Path(openram.__file__).resolve().parent
                / "technology" / "sky130" / "tech" / "pdk.py")
    spec = importlib.util.spec_from_file_location("sky130_pdk_test_mod", pdk_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write_magic_tech(root_dir, contents):
    magic_dir = Path(root_dir) / "sky130A" / "libs.tech" / "magic"
    magic_dir.mkdir(parents=True, exist_ok=True)
    (magic_dir / "sky130A.tech").write_text(contents, encoding="utf-8")


class ptx_narrow_model_test(openram_test):

    def runTest(self):
        config_file = "{}/tests/configs/config".format(os.getenv("OPENRAM_HOME"))
        openram.init_openram(config_file, is_unit_test=True)
        self.addCleanup(openram.end_openram)
        OPTS.netlist_only = True

        from openram import tech
        ptx_module = importlib.import_module("openram.modules.ptx")
        sky130_pdk = _load_sky130_pdk_helper()

        with tempfile.TemporaryDirectory() as tmpdir:
            pdk_with = os.path.join(tmpdir, "with_special")
            pdk_without = os.path.join(tmpdir, "without_special")
            pdk_comment = os.path.join(tmpdir, "comment_only")
            pdk_missing = os.path.join(tmpdir, "missing_tech")

            _write_magic_tech(pdk_with, WITH_SPECIAL_NFET_TECH)
            _write_magic_tech(pdk_without, WITHOUT_SPECIAL_NFET_TECH)
            _write_magic_tech(pdk_comment, COMMENTED_SPECIAL_NFET_TECH)

            self.assertTrue(
                sky130_pdk.pdk_has_device(sky130_pdk.NARROW_NMOS_MODEL,
                                          pdk_root=pdk_with)
            )
            self.assertFalse(
                sky130_pdk.pdk_has_device(sky130_pdk.NARROW_NMOS_MODEL,
                                          pdk_root=pdk_without)
            )
            self.assertFalse(
                sky130_pdk.pdk_has_device(sky130_pdk.NARROW_NMOS_MODEL,
                                          pdk_root=pdk_comment)
            )
            self.assertFalse(
                sky130_pdk.pdk_has_device(sky130_pdk.NARROW_NMOS_MODEL,
                                          pdk_root=pdk_missing)
            )
            self.assertFalse(
                sky130_pdk.pdk_has_device(sky130_pdk.NARROW_NMOS_MODEL,
                                          pdk_root="")
            )

            sky130_spice = {
                "nmos": "sky130_fd_pr__nfet_01v8",
                "pmos": "sky130_fd_pr__pfet_01v8",
            }

            sky130_pdk.configure_narrow_models(sky130_spice, pdk_root=pdk_with)
            self.assertEqual(sky130_spice.get("nmos_narrow"),
                             "sky130_fd_pr__special_nfet_01v8")
            self.assertEqual(sky130_spice.get("nmos_narrow_max_width"), 0.42)

            probe = ptx_module.ptx.__new__(ptx_module.ptx)
            with patch.dict(ptx_module.spice, sky130_spice, clear=True):
                probe.tx_type = "nmos"
                probe.tx_width = 0.36
                self.assertEqual(probe.get_model_name(),
                                 "sky130_fd_pr__special_nfet_01v8")
                probe.tx_width = 0.42
                self.assertEqual(probe.get_model_name(),
                                 "sky130_fd_pr__nfet_01v8")
                probe.tx_width = 0.74
                self.assertEqual(probe.get_model_name(),
                                 "sky130_fd_pr__nfet_01v8")
                probe.tx_type = "pmos"
                probe.tx_width = 0.36
                self.assertEqual(probe.get_model_name(),
                                 "sky130_fd_pr__pfet_01v8")

            sky130_pdk.configure_narrow_models(sky130_spice,
                                               pdk_root=pdk_with,
                                               use_klayout=True)
            self.assertNotIn("nmos_narrow", sky130_spice)
            self.assertNotIn("nmos_narrow_max_width", sky130_spice)

            sky130_pdk.configure_narrow_models(sky130_spice, pdk_root=pdk_with)
            sky130_pdk.configure_narrow_models(sky130_spice, pdk_root=pdk_without)
            self.assertNotIn("nmos_narrow", sky130_spice)
            self.assertNotIn("nmos_narrow_max_width", sky130_spice)

            with patch.dict(ptx_module.spice, sky130_spice, clear=True):
                probe.tx_type = "nmos"
                probe.tx_width = 0.36
                self.assertEqual(probe.get_model_name(),
                                 "sky130_fd_pr__nfet_01v8")

        min_w = tech.drc["minwidth_tx"]
        wide_w = min_w * 2
        threshold_w = min_w * 1.5
        base_nmos = tech.spice["nmos"]
        base_pmos = tech.spice["pmos"]

        with patch.dict(ptx_module.spice,
                        {"nmos_narrow": "narrow_nmos_test_model",
                         "nmos_narrow_max_width": threshold_w}):
            factory.reset()
            narrow_nmos = factory.create(module_type="ptx",
                                         width=min_w,
                                         mults=1,
                                         tx_type="nmos")
            wide_nmos = factory.create(module_type="ptx",
                                       width=wide_w,
                                       mults=1,
                                       tx_type="nmos")
            narrow_pmos = factory.create(module_type="ptx",
                                         width=min_w,
                                         mults=1,
                                         tx_type="pmos")
            self.assertEqual(narrow_nmos.model_name, "narrow_nmos_test_model")
            self.assertIn("narrow_nmos_test_model", narrow_nmos.spice_device)
            self.assertEqual(wide_nmos.model_name, base_nmos)
            self.assertIn(base_nmos, wide_nmos.spice_device)
            self.assertEqual(narrow_pmos.model_name, base_pmos)

        no_narrow_spice = dict(ptx_module.spice)
        no_narrow_spice.pop("nmos_narrow", None)
        no_narrow_spice.pop("nmos_narrow_max_width", None)
        with patch.dict(ptx_module.spice, no_narrow_spice, clear=True):
            factory.reset()
            fallback_nmos = factory.create(module_type="ptx",
                                           width=min_w,
                                           mults=1,
                                           tx_type="nmos")
            self.assertEqual(fallback_nmos.model_name, base_nmos)

        if OPTS.tech_name == "sky130":
            expected = (sky130_pdk.NARROW_NMOS_MODEL
                        if sky130_pdk.pdk_has_device(sky130_pdk.NARROW_NMOS_MODEL)
                        else None)
            self.assertEqual(tech.spice.get("nmos_narrow"), expected)


if __name__ == "__main__":
    (OPTS, args) = openram.parse_args()
    del sys.argv[1:]
    header(__file__, OPTS.tech_name)
    unittest.main(testRunner=debugTestRunner())
