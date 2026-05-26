"""Make the hyphenated voice-agent folder importable as `voice_agent_pkg`."""

from __future__ import annotations

import importlib.util
import pathlib
import sys
import types

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _load(name: str, path: pathlib.Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# Provide `azure_speech` and `main` modules at top level for the WS app to import.
if "azure_speech" not in sys.modules:
    _load("azure_speech", ROOT / "azure_speech.py")
if "voice_main" not in sys.modules:
    _load("voice_main", ROOT / "main.py")
