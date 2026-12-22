#!/usr/bin/env python3

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + "/../build")

from pywpsrpc import common


class TestCommon(unittest.TestCase):

    def test_guid_data4_roundtrip(self):
        data4 = [0x99, 0xaa, 0xbb, 0xcc, 0xdd, 0xee, 0xff, 0x00]
        guid = common.GUID(0x11223344, 0x5566, 0x7788, data4)
        self.assertEqual(list(guid.Data4), data4)

        new_data4 = list(reversed(data4))
        guid.Data4 = new_data4
        self.assertEqual(list(guid.Data4), new_data4)

    def test_guid_data4_requires_8_bytes(self):
        guid = common.GUID(0x11223344, 0x5566, 0x7788, [0] * 8)
        with self.assertRaises(ValueError):
            guid.Data4 = [1, 2, 3]


if __name__ == "__main__":
    unittest.main()
