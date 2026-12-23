import importlib
import re
import unittest
from pathlib import Path

import windytranslate as wt

ROOT = Path(__file__).resolve().parent.parent
PROJECT = (ROOT / "pyproject.toml").read_text(encoding="utf-8")


class Version(unittest.TestCase):
    def test_the_three_places_agree(self):
        built = re.search(r'^version = "([^"]+)"$', PROJECT, re.M).group(1)
        self.assertEqual(wt.__version__, built)
        self.assertEqual(importlib.import_module("windytranslate.catalogue").USER_AGENT, "windytranslate-python/" + built)

    def test_intel_macs_get_the_numpy_their_torch_was_built_for(self):
        self.assertIn("\"numpy<2; sys_platform == 'darwin' and platform_machine == 'x86_64'\"", PROJECT)


if __name__ == "__main__":
    unittest.main()
