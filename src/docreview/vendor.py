"""Load the preserved Anthropic helper without cwd or host-plugin assumptions.

The upstream ``scripts/`` directory is a source root: ``comment.py`` imports
``office.helpers``, and ``office`` is a namespace package (no ``__init__.py``).
Put that root on ``sys.path`` only for the import, then restore it so the
toolkit never shadows an unrelated ``office`` package for the caller.
"""
from pathlib import Path
import importlib.util
import sys

ROOT = Path(__file__).resolve().parents[2]
if not (ROOT / "vendor" / "anthropic-docx").exists():
    installed = Path(sys.prefix) / "share" / "docreview-kit" / "vendor"
    if installed.exists():
        ROOT = installed.parent
OFFICIAL = ROOT / "vendor" / "anthropic-docx" / "scripts"


def _load_comment():
    spec = importlib.util.spec_from_file_location(
        "docreview_official_comment", OFFICIAL / "comment.py")
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load preserved comment helper from {OFFICIAL}")
    module = importlib.util.module_from_spec(spec)
    saved = sys.path[:]
    try:
        sys.path.insert(0, str(OFFICIAL))
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = saved
    return module


def add_official_comment(unpacked_dir: Path, text: str, author: str) -> int:
    module = _load_comment()
    cid, _, _ = module.add_comment(unpacked_dir, text, author=author, initials="DR")
    return cid
