"""Process-cleanup helpers shared by the RPC test scripts.

WPS automation processes are launched by the SDK.  ``getProcessPid()``
returns the PID of the ``/usr/bin/<app>`` wrapper (a bash script), and it
may return ``-1`` when an existing automation instance was reused.  Tests
must therefore not rely on ``Quit()`` or on the PID alone.
"""

import functools
import os
import tempfile
from contextlib import contextmanager

import psutil


_RPC_APPS = {"et", "wps", "wpp"}
_IGNORED_ERRORS = (
    psutil.NoSuchProcess,
    psutil.AccessDenied,
    psutil.ZombieProcess,
)


def _matches_app(proc, app):
    try:
        cmdline = proc.cmdline()
    except _IGNORED_ERRORS:
        return False

    if not cmdline or "-automation" not in cmdline:
        return False

    # The wrapper is ``/bin/bash /usr/bin/et -automation ...`` and the
    # real process is ``/usr/lib/office6/et -automation ...``.
    for arg in cmdline[:3]:
        if os.path.basename(arg) == app:
            return True
    return False


def _rpc_processes(app):
    for proc in psutil.process_iter(["pid"]):
        if _matches_app(proc, app):
            yield proc


def _kill_process_tree(proc):
    try:
        children = proc.children(recursive=True)
    except _IGNORED_ERRORS:
        children = []

    procs = children + [proc]
    for p in procs:
        try:
            p.kill()
        except _IGNORED_ERRORS:
            pass

    try:
        psutil.wait_procs(procs, timeout=3)
    except Exception:
        pass


def kill_rpc_process(app, rpc=None, pid=None):
    """Kill the automation process tree used by a test.

    ``app`` is one of ``"et"``, ``"wps"`` or ``"wpp"``.  A valid PID from
    ``rpc.getProcessPid()`` is killed first, then any remaining
    ``-automation`` process for that app is cleaned up as a fallback.  The
    fallback is required both when ``getProcessPid()`` returns ``-1`` and
    when the wrapper exits before its child.
    """
    if app not in _RPC_APPS:
        raise ValueError("unknown WPS RPC app: {!r}".format(app))

    target_pid = pid
    if target_pid is None and rpc is not None:
        try:
            hr, target_pid = rpc.getProcessPid()
        except Exception:
            target_pid = None
        else:
            if hr != 0:
                target_pid = None

    if isinstance(target_pid, int) and target_pid > 0:
        try:
            _kill_process_tree(psutil.Process(target_pid))
        except _IGNORED_ERRORS:
            pass

    for proc in list(_rpc_processes(app)):
        _kill_process_tree(proc)


def with_rpc_cleanup(app):
    """Decorator that kills automation processes started by a script function.

    Only processes that appeared while the function was running are killed,
    so an already-running WPS automation instance is not touched.
    """
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            before = {proc.pid for proc in _rpc_processes(app)}
            try:
                return func(*args, **kwargs)
            finally:
                for proc in list(_rpc_processes(app)):
                    if proc.pid not in before:
                        _kill_process_tree(proc)
        return wrapper
    return decorator


@contextmanager
def temp_workdir():
    """Change into a temporary directory for the duration of a test."""
    old_cwd = os.getcwd()
    with tempfile.TemporaryDirectory(prefix="pywpsrpc-test-") as tmpdir:
        os.chdir(tmpdir)
        try:
            yield tmpdir
        finally:
            os.chdir(old_cwd)


def with_temp_workdir(func):
    """Run a test function in a temporary working directory."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        with temp_workdir():
            return func(*args, **kwargs)
    return wrapper
