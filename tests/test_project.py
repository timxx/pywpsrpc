#!/usr/bin/env python3

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.realpath(__file__))))

import project


class TestProject(unittest.TestCase):

    def test_detect_rpc_lib_prefers_wpsqt(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            for suffix in ("wpsqt", "sysqt5"):
                open(os.path.join(tmpdir, "librpcwpsapi_%s.so" % suffix),
                     "wb").close()

            self.assertEqual(
                project._detect_rpc_lib(tmpdir, "wps"), "rpcwpsapi_wpsqt")
            self.assertEqual(
                project._require_rpc_lib(tmpdir, "wps"), "rpcwpsapi_wpsqt")

    def test_detect_rpc_lib_falls_back_to_sysqt5(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            open(os.path.join(tmpdir, "librpcetapi_sysqt5.so"),
                 "wb").close()

            self.assertEqual(
                project._detect_rpc_lib(tmpdir, "et"), "rpcetapi_sysqt5")

    def test_require_rpc_lib_reports_missing_library(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            self.assertIsNone(project._detect_rpc_lib(tmpdir, "wpp"))
            with self.assertRaises(project.sipbuild.UserException):
                project._require_rpc_lib(tmpdir, "wpp")


if __name__ == "__main__":
    unittest.main()
