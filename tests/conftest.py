import shutil
import sys
from pathlib import Path

import pytest

sys.dont_write_bytecode = True

FIXTURES = Path(__file__).parent / "fixtures" / "library"


@pytest.fixture
def lib_dir(tmp_path):
    """A fresh copy of the fictional test library."""
    dst = tmp_path / "library"
    shutil.copytree(FIXTURES, dst)
    return dst
