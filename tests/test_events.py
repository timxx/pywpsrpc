#!/usr/bin/env python3

import gc
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)) + "/../build")

from rpchelper import kill_rpc_process
from pywpsrpc import RpcProxy
from pywpsrpc.common import FAILED
from pywpsrpc.rpcwpsapi import createWpsRpcInstance, wpsapi
from pywpsrpc.rpcetapi import createEtRpcInstance, etapi


class TestEventCallbacks(unittest.TestCase):

    def test_document_before_save_callbacks(self):
        hr, rpc = createWpsRpcInstance()
        self.assertFalse(FAILED(hr))
        self.addCleanup(kill_rpc_process, "wps", rpc)
        # Use the raw API so no RpcProxy wrapper keeps extra references to
        # the document while the reference count is checked below.
        hr, app = rpc.getWpsApplication()
        self.assertFalse(FAILED(hr))

        saved_docs = []
        unraisable = []
        old_hook = sys.unraisablehook

        def hook(args):
            unraisable.append(args)

        def raise_in_callback(doc):
            raise RuntimeError("event callback boom")

        def capture_doc(doc):
            saved_docs.append(doc)
            # A single-element tuple used to leave an IndexError pending
            # and the document reference was never released.
            return (True,)

        sys.unraisablehook = hook
        try:
            for func in (raise_in_callback, capture_doc):
                hr = rpc.registerEvent(app,
                                       wpsapi.DIID_ApplicationEvents4,
                                       "DocumentBeforeSave",
                                       func)
                self.assertFalse(FAILED(hr))

            hr, doc = app.Documents.Add()
            self.assertFalse(FAILED(hr))
            with tempfile.TemporaryDirectory() as tmpdir:
                doc.SaveAs2(os.path.join(tmpdir, "event.doc"))
            # The RPC call must complete and the application stay usable.
            self.assertEqual(doc.Name, "event.doc")
        finally:
            sys.unraisablehook = old_hook

        self.assertTrue(any(
            args.exc_type is RuntimeError
            and str(args.exc_value) == "event callback boom"
            for args in unraisable))

        # Let the tracebacks held by the hook release their frames before
        # checking whether the event dispatch leaked the document wrapper.
        unraisable.clear()
        gc.collect()

        self.assertTrue(saved_docs)
        self.assertEqual(
            sys.getrefcount(saved_docs[0]), len(saved_docs) + 2,
            "event callback leaked a reference to the document")

        doc.Close()
        app.Quit()

    def test_workbook_after_save_passes_bool(self):
        hr, rpc = createEtRpcInstance()
        self.assertFalse(FAILED(hr))
        self.addCleanup(kill_rpc_process, "et", rpc)
        app = RpcProxy(rpc.getEtApplication())

        results = []

        def on_after_save(wb, success):
            results.append(success)

        hr = rpc.registerEvent(app.rpc_object,
                               etapi.DIID_AppEvents,
                               "WorkbookAfterSave",
                               on_after_save)
        self.assertFalse(FAILED(hr))

        workbook = app.Workbooks.Add()
        with tempfile.TemporaryDirectory() as tmpdir:
            workbook.SaveAs(os.path.join(tmpdir, "event.xls"))

        self.assertTrue(results)
        self.assertIs(results[-1], True)
        workbook.Close(False)
        app.Quit()


if __name__ == "__main__":
    unittest.main()
