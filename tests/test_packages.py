"""Builds both packages and opens them: what goes to PyPI can never be taken back."""
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

import windytranslate as wt

ROOT = Path(__file__).resolve().parent.parent
CODE = {"windytranslate/" + n for n in ("__init__.py", "catalogue.py", "cli.py", "local.py")}
# .gitignore and PKG-INFO are added by hatchling itself; 0.1.0 has them too.
SOURCE = {"src/" + n for n in CODE} | {"tests/test_catalogue.py", "README.md", "LICENSE", "pyproject.toml", ".gitignore", "PKG-INFO"}


class Packages(unittest.TestCase):
    def test_nothing_but_the_package_is_in_them(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run([sys.executable, "-m", "hatchling", "build", "-d", tmp], cwd=ROOT, check=True, capture_output=True)
            name = f"windytranslate-{wt.__version__}"
            with tarfile.open(Path(tmp) / f"{name}.tar.gz") as t:
                self.assertEqual({m.name.split("/", 1)[1] for m in t.getmembers() if m.isfile()}, SOURCE)
            with zipfile.ZipFile(Path(tmp) / f"{name}-py3-none-any.whl") as z:
                info = f"{name}.dist-info/"
                self.assertEqual(set(z.namelist()), CODE | {info + n for n in ("METADATA", "WHEEL", "RECORD", "entry_points.txt", "licenses/LICENSE")})


if __name__ == "__main__":
    unittest.main()
