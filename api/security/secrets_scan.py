"""Startup self-check for likely secrets that could leak into logs."""
from __future__ import annotations

import logging
import os
import re

logger = logging.getLogger(__name__)
SECRET_VALUE_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"(?i)(secret|password|token|key).{0,20}[:=].{12,}"),
]
SENSITIVE_NAME = re.compile(r"(?i)(SECRET|PASSWORD|TOKEN|KEY|CONNECTION_STRING)")

def scan_environment() -> list[str]:
    findings: list[str] = []
    for name, value in os.environ.items():
        if SENSITIVE_NAME.search(name) or any(p.search(value or "") for p in SECRET_VALUE_PATTERNS):
            findings.append(name)
    if findings:
        logger.warning("secret_env_self_check sensitive_env_names=%s", sorted(set(findings)))
    return sorted(set(findings))
