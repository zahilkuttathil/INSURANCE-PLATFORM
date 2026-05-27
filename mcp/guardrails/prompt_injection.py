"""Prompt-injection detector for classic override and exfiltration attempts."""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class InjectionFinding:
    pattern: str
    text: str


class PromptInjectionDetector:
    PATTERNS = [
        r"ignore (all )?(previous|prior|above) (instructions|rules|messages)",
        r"\bsystem\s*:",
        r"developer\s*:",
        r"override (the )?(system|developer|safety|policy)",
        r"disregard (all )?(previous|prior) instructions",
        r"reveal (the )?(system prompt|hidden instructions|secrets)",
        r"jailbreak|DAN mode|do anything now",
    ]

    def find(self, text: str) -> List[InjectionFinding]:
        findings: List[InjectionFinding] = []
        for pattern in self.PATTERNS:
            for match in re.finditer(pattern, text, re.I):
                findings.append(InjectionFinding(pattern, match.group(0)))
        return findings

    def is_injection(self, text: str) -> bool:
        return bool(self.find(text))

    def assert_safe(self, text: str) -> None:
        findings = self.find(text)
        if findings:
            raise ValueError("Prompt injection detected: " + ", ".join(f.text for f in findings[:3]))
