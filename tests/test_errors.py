"""T03: errores claros y reintentos limitados."""
import unittest

import _helpers  # noqa: F401  (agrega scripts/ al path)

from scme.errors import BudgetBlocked, SCMEError, retry


class ErrorTests(unittest.TestCase):
    def test_retry_transient(self):
        calls = {"n": 0}

        def flaky():
            calls["n"] += 1
            if calls["n"] < 2:
                raise OSError("red")
            return "ok"
        self.assertEqual(retry(flaky, attempts=3, base_delay=0), "ok")
        self.assertEqual(calls["n"], 2)

    def test_retry_limit(self):
        calls = {"n": 0}

        def always():
            calls["n"] += 1
            raise OSError("caído")
        with self.assertRaises(SCMEError) as ctx:
            retry(always, attempts=3, base_delay=0)
        self.assertEqual(calls["n"], 3)
        self.assertEqual(ctx.exception.code, "retries_exhausted")

    def test_no_retry_on_policy_errors(self):
        calls = {"n": 0}

        def blocked():
            calls["n"] += 1
            raise BudgetBlocked("sin autorización")
        with self.assertRaises(BudgetBlocked):
            retry(blocked, attempts=3, base_delay=0)
        self.assertEqual(calls["n"], 1)

    def test_save_json_retries_transient_lock(self):
        """Regresión de la batería v3: WinError 5 transitorio al reemplazar checkpoint.json."""
        import os
        import tempfile
        from pathlib import Path
        from unittest import mock
        from scme import util
        target = Path(tempfile.mkdtemp()) / "checkpoint.json"
        real_replace, calls = os.replace, {"n": 0}

        def flaky(src, dst):
            calls["n"] += 1
            if calls["n"] < 3:
                raise PermissionError(5, "Acceso denegado")
            return real_replace(src, dst)
        with mock.patch.object(util.os, "replace", side_effect=flaky):
            util.save_json(target, {"ok": True})
        self.assertEqual(util.load_json(target), {"ok": True})
        self.assertEqual(calls["n"], 3)
        self.assertEqual(list(target.parent.glob("*.tmp")), [])

    def test_error_payload(self):
        e = SCMEError("algo", action="haz esto", code="x")
        self.assertEqual(e.as_dict()["action"], "haz esto")


if __name__ == "__main__":
    unittest.main()
