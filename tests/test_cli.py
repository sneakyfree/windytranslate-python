import io
import os
import subprocess
import sys
import unittest
import urllib.error
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from windytranslate import cli

SRC = str(Path(__file__).resolve().parent.parent / "src")


class Cli(unittest.TestCase):
    def run_main(self, *argv, **patches):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err), mock.patch.multiple(cli, **patches):
            return cli.main(list(argv)), out.getvalue(), err.getvalue()

    def test_a_failure_is_one_line_not_a_traceback(self):
        for wrong, word in [(LookupError("no model for en -> xx"), "no model"), (urllib.error.URLError("offline"), "cannot reach"),
                            (ImportError("local translation needs: pip install"), "pip install"), (ValueError("multi-target"), "multi-target")]:
            code, out, err = self.run_main("find", "en", "xx", candidates=mock.Mock(side_effect=wrong))
            self.assertEqual((code, out, err.count("\n")), (1, "", 1))
            self.assertIn(word, err)

    def _child(self, **env):
        code = ("import sys, types; sys.stdout.reconfigure(encoding='cp1252'); m = types.ModuleType('windytranslate.local'); "
                "m.translate = lambda *a: '\\u0413\\u0434\\u0435 \\u0432\\u043e\\u043a\\u0437\\u0430\\u043b?'; sys.modules['windytranslate.local'] = m; "
                "from windytranslate.cli import main; sys.exit(main(['translate', 'en', 'ru', 'x']))")
        clean = {k: v for k, v in os.environ.items() if k != "PYTHONIOENCODING"}
        return subprocess.run([sys.executable, "-c", code], capture_output=True, env={**clean, "PYTHONPATH": SRC, **env})

    def test_a_russian_answer_in_a_western_pipe(self):
        done = self._child()
        self.assertEqual((done.returncode, done.stdout.decode("utf-8").strip()), (0, "Где вокзал?"), done.stderr)

    def test_the_encoding_somebody_asked_for_stays(self):
        done = self._child(PYTHONIOENCODING="cp1252")
        self.assertEqual((done.returncode, done.stdout.decode("cp1252").strip()), (0, "??? ???????"), done.stderr)


if __name__ == "__main__":
    unittest.main()
