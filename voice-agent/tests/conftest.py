"""Make the hyphenated voice-agent folder importable for tests."""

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

for module_name in ["transcription", "tts", "intent_classifier", "azure_speech", "streaming", "observability", "wake_word", "conversation_manager", "barge_in"]:
    if module_name not in sys.modules:
        _load(module_name, ROOT / f"{module_name}.py")
if "voice_main" not in sys.modules:
    _load("voice_main", ROOT / "main.py")
