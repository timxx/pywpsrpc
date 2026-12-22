#!/usr/bin/env python3

import os
import subprocess
import sys
import unittest


class TestIssue122(unittest.TestCase):

    def test_import_no_shutdown_crash(self):
        build_dir = os.path.realpath(
            os.path.join(os.path.dirname(__file__), "..", "build"))
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(
            [build_dir, env.get("PYTHONPATH", "")])

        result = subprocess.run(
            [sys.executable, "-c", "import pywpsrpc.common"],
            cwd=build_dir,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode())


if __name__ == "__main__":
    unittest.main()
