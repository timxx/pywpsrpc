#!/usr/bin/env python3

import math
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + "/../build")

from pywpsrpc.common import S_OK
from pywpsrpc.utils import RpcException, RpcMethod


class _FakeProxy(object):
    def __init__(self, use_exception=False):
        self.last_error = S_OK
        self.use_exception = use_exception


class TestUtils(unittest.TestCase):

    def test_rpc_exception_args_and_str(self):
        error = RpcException("boom", 0x80004005)
        self.assertEqual(error.args, ("boom",))
        self.assertEqual(str(error), "RpcException: boom (0x80004005)")

    def test_rpc_method_preserves_bool_return(self):
        proxy = _FakeProxy()
        self.assertFalse(RpcMethod(math.isnan, proxy)(1.0))
        self.assertTrue(RpcMethod(math.isnan, proxy)(float("nan")))
        self.assertEqual(proxy.last_error, S_OK)

    def test_rpc_method_preserves_object_return(self):
        proxy = _FakeProxy()
        result = RpcMethod(dir, proxy)([])
        self.assertEqual(result, dir([]))
        self.assertIsInstance(result, list)
        self.assertEqual(proxy.last_error, S_OK)


if __name__ == "__main__":
    unittest.main()
