"""Detached Ed25519 signature support for agent manifests."""
from __future__ import annotations

import argparse
import base64
import os
from pathlib import Path


def _key_bytes() -> bytes:
    raw = os.getenv("MANIFEST_ED25519_PRIVATE_KEY", "")
    if not raw:
        raise RuntimeError("MANIFEST_ED25519_PRIVATE_KEY is required (base64/raw 32-byte Ed25519 seed).")
    try:
        data = base64.b64decode(raw)
        if len(data) in {32, 64}:
            return data[:32]
    except Exception:
        pass
    data = raw.encode("utf-8")
    if len(data) < 32:
        raise RuntimeError("MANIFEST_ED25519_PRIVATE_KEY must contain at least 32 bytes.")
    return data[:32]


def sign_manifest(path: Path) -> Path:
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey  # type: ignore
    except Exception as exc:
        raise RuntimeError("cryptography is required for Ed25519 manifest signing") from exc
    private = Ed25519PrivateKey.from_private_bytes(_key_bytes())
    signature = private.sign(path.read_bytes())
    out = path.with_suffix(path.suffix + ".sig")
    out.write_text(base64.b64encode(signature).decode("ascii") + "\n", encoding="utf-8")
    return out


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest")
    args = parser.parse_args()
    print(sign_manifest(Path(args.manifest)))


if __name__ == "__main__":
    main()
