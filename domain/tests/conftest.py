import json
import sys
from pathlib import Path

import pytest

# Ensure the repo root is on sys.path so `import domain.*` works regardless
# of where pytest is invoked from.
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

FIXTURE_DIR = Path(__file__).resolve().parents[1] / "test_data"


@pytest.fixture
def fixture_dir() -> Path:
    return FIXTURE_DIR


@pytest.fixture
def load_fixture():
    def _load(name: str):
        with (FIXTURE_DIR / name).open("r", encoding="utf-8") as fh:
            return json.load(fh)
    return _load
