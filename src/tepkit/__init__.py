from importlib import metadata
from pathlib import Path

_current_file_path = Path(__file__).resolve()
PACKAGE_ROOT = _current_file_path.parent
PATH_SHORTCUTS = {"test_files": PACKAGE_ROOT.parent.parent / "tests" / "test_files"}

try:
    __version__ = metadata.version("tepkit")
except metadata.PackageNotFoundError:
    __version__ = "Unknown"
