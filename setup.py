import hashlib
import json
from pathlib import Path

from setuptools import setup
from setuptools.command.install import install


class InstallWithOfficialSource(install):
    """Keep the preserved upstream skill available after a normal pip install."""
    def run(self):
        super().run()
        source = Path(__file__).parent / "vendor"
        target = Path(self.install_data) / "share" / "docreview-kit" / "vendor"
        target.mkdir(parents=True, exist_ok=True)
        for path in source.rglob("*"):
            if path.is_file():
                dest = target / path.relative_to(source)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(path.read_bytes())
        hashes = {p.relative_to(target).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in target.rglob("*") if p.is_file()}
        expected_file = Path(__file__).parent / "vendor/anthropic-docx.sha256.json"
        expected = json.loads(expected_file.read_text(encoding="utf-8"))["files"]
        actual = {k.removeprefix("anthropic-docx/"): v for k, v in hashes.items() if k.startswith("anthropic-docx/")}
        if actual != expected:
            raise RuntimeError("Vendored Anthropic source failed hash verification")


setup(cmdclass={"install": InstallWithOfficialSource})
