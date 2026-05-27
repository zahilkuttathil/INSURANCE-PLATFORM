"""Auditor-facing decision export formats."""
from __future__ import annotations

import csv
import io
import json
from typing import Any, Iterable


def _row(record: Any) -> dict[str, Any]:
    if hasattr(record, "model_dump"):
        return record.model_dump(mode="json")
    return dict(record)


class AuditExporter:
    """Export decision records as JSON, CSV, or a deterministic PDF placeholder."""

    def export(self, records: Iterable[Any], fmt: str = "json") -> str | bytes:
        rows = [_row(r) for r in records]
        fmt = fmt.lower()
        if fmt == "json":
            return json.dumps(rows, sort_keys=True, indent=2, default=str)
        if fmt == "csv":
            return self.to_csv(rows)
        if fmt == "pdf":
            return self.to_pdf_placeholder(rows)
        raise ValueError(f"unsupported audit export format: {fmt}")

    def to_csv(self, rows: list[dict[str, Any]]) -> str:
        if not rows:
            return ""
        fieldnames = sorted({k for row in rows for k in row})
        buf = io.StringIO(newline="")
        writer = csv.DictWriter(buf, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v, default=str) if isinstance(v, (dict, list)) else v for k, v in row.items()})
        return buf.getvalue()

    def to_pdf_placeholder(self, rows: list[dict[str, Any]]) -> bytes:
        body = ["%PDF-PLACEHOLDER-1.0", "Domain v2.0 Audit Review Export", f"records={len(rows)}"]
        body.extend(f"{r.get('rule_id', 'UNKNOWN')}:{r.get('outcome', '')}:{r.get('record_hash', '')}" for r in rows)
        return ("\n".join(body) + "\n%%EOF").encode("utf-8")


export_decisions = AuditExporter().export
