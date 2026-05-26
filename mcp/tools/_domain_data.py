"""Shared domain fixture/reference helpers for MCP tools."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, Iterable, List, Optional

ROOT = Path(__file__).resolve().parents[2]
TEST_DATA_DIR = ROOT / "domain" / "test_data"
REFERENCE_DIR = ROOT / "domain" / "reference"

MODEL_IMPORTS = {
    "medical_professional": ("domain.models.medical_professional", "MedicalProfessionalClaim"),
    "medical_institutional": ("domain.models.medical_institutional", "MedicalInstitutionalClaim"),
    "dental": ("domain.models.dental", "DentalClaim"),
    "pharmacy": ("domain.models.pharmacy", "PharmacyClaim"),
    "vision_medical": ("domain.models.vision_medical", "VisionMedicalClaim"),
    "vision_benefit": ("domain.models.vision_benefit", "VisionBenefitClaim"),
    "reimbursement": ("domain.models.reimbursement", "ReimbursementClaim"),
    "life": ("domain.models.life", "LifeClaim"),
    "underwriting": ("domain.models.underwriting_life_health", "LifeHealthUnderwritingApplication"),
    "mortgage": ("domain.models.mortgage_application", "MortgageApplication"),
}

STATUS_MAP = {"submitted": "pending", "in_review": "review", "needs_info": "review", "approved": "approved", "denied": "denied", "paid": "approved"}


def _read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _infer_domain(path: Path, data: Dict[str, Any]) -> str:
    if data.get("claim_type"):
        return str(data["claim_type"])
    name = path.stem
    for suffix in ("_valid_1", "_valid_2", "_invalid", "_fail_tds"):
        name = name.replace(suffix, "")
    if name == "underwriting":
        return "applications"
    if name.startswith("mortgage"):
        return "applications"
    return name


def fixture_records() -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    if not TEST_DATA_DIR.exists():
        return records
    for path in sorted(TEST_DATA_DIR.glob("*.json")):
        try:
            data = _read_json(path)
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        domain = _infer_domain(path, data)
        entity_id = data.get("claim_id") or data.get("application_id") or data.get("id") or path.stem.upper()
        raw_status = str(data.get("status", "submitted")).lower()
        status = STATUS_MAP.get(raw_status, raw_status if raw_status else "pending")
        amount = data.get("total_billed", {}).get("amount") if isinstance(data.get("total_billed"), dict) else None
        records.append({
            "id": entity_id,
            "claim_id": data.get("claim_id"),
            "application_id": data.get("application_id", entity_id if domain == "applications" else None),
            "domain": domain,
            "status": status,
            "amount": float(amount) if amount is not None else None,
            "policy_number": data.get("policy_number"),
            "source_file": str(path.relative_to(ROOT)),
            "data": data,
        })
    return records


def find_fixture(entity_id: Optional[str] = None, domain: Optional[str] = None) -> Optional[Dict[str, Any]]:
    records = fixture_records()
    if entity_id:
        wanted = entity_id.upper()
        for record in records:
            ids = {str(record.get("id", "")).upper(), str(record.get("claim_id", "")).upper(), str(record.get("application_id", "")).upper()}
            if wanted in ids:
                return record
    if domain:
        for record in records:
            if record["domain"] == domain:
                return record
    return records[0] if records else None


def _objectify(value: Any) -> Any:
    if isinstance(value, dict):
        return SimpleNamespace(**{k: _objectify(v) for k, v in value.items()})
    if isinstance(value, list):
        return [_objectify(v) for v in value]
    return value


def model_for_record(record: Dict[str, Any]) -> Any:
    data = record["data"]
    domain = record["domain"]
    target = MODEL_IMPORTS.get(domain)
    if target:
        try:
            module_name, class_name = target
            module = __import__(module_name, fromlist=[class_name])
            return getattr(module, class_name).model_validate(data)
        except Exception:
            pass
    return _objectify(data)


def synthesize_claim(args: Dict[str, Any]) -> Any:
    domain = args.get("domain") or args.get("claim_type") or "medical_professional"
    record = find_fixture(args.get("claim_id"), domain)
    if record:
        return model_for_record(record)
    amount = args.get("amount", 1000.0)
    data = {
        "claim_id": args.get("claim_id", "CLM-SYNTH"),
        "claim_type": domain,
        "policy_number": args.get("policy_number", "POL-SYNTH"),
        "member": {"first_name": "JANE", "last_name": "DOE", "date_of_birth": "1980-05-12", "sex": "F"},
        "total_billed": {"amount": str(amount), "currency": "CAD"},
        "billing_provider": {"npi": "1234567893", "name": "SYNTHETIC CLINIC", "in_network": bool(args.get("in_network", True))},
        "diagnosis_codes": args.get("diagnosis_codes", ["E11.9"]),
        "service_lines": [{"line_number": 1, "service_date": "2025-01-01", "units": "1", "billed_amount": {"amount": str(amount), "currency": "CAD"}, "cpt_hcpcs_code": args.get("procedure_code", "99213"), "place_of_service": "11", "diagnosis_pointers": [1]}],
    }
    record = {"id": data["claim_id"], "claim_id": data["claim_id"], "domain": domain, "data": data}
    return model_for_record(record)


def amount_for_claim(args: Dict[str, Any]) -> float:
    if args.get("amount") is not None:
        return float(args["amount"])
    record = find_fixture(args.get("claim_id"), args.get("domain"))
    if record and record.get("amount") is not None:
        return float(record["amount"])
    return 1000.0


def reference_documents() -> List[Dict[str, Any]]:
    docs: List[Dict[str, Any]] = []
    try:
        from domain.reference.loader import ReferenceCatalog  # type: ignore
        catalog = ReferenceCatalog()
        for item in catalog.load_all():
            docs.append({"id": item.get("id"), "title": item.get("title", item.get("term", "")), "text": json.dumps(item), "source": "domain.reference"})
    except Exception:
        pass
    if REFERENCE_DIR.exists():
        for path in sorted(REFERENCE_DIR.glob("*.json")):
            try:
                payload = _read_json(path)
            except Exception:
                continue
            items = payload if isinstance(payload, list) else [payload]
            for i, item in enumerate(items):
                docs.append({"id": f"{path.stem}-{i}", "title": item.get("title", item.get("term", path.stem)) if isinstance(item, dict) else path.stem, "text": json.dumps(item), "source": str(path.relative_to(ROOT))})
    for record in fixture_records():
        docs.append({"id": record["id"], "title": f"{record['domain']} {record['id']}", "text": json.dumps(record["data"]), "source": record["source_file"], "domain": record["domain"]})
    docs.extend([
        {"id": "glossary-deductible", "title": "Deductible", "text": "A deductible is the amount the member pays before plan benefits and coinsurance apply.", "source": "built-in-glossary"},
        {"id": "glossary-coinsurance", "title": "Coinsurance", "text": "Coinsurance is the member percentage share after deductible; the plan pays the remaining allowed amount.", "source": "built-in-glossary"},
        {"id": "policy-in-network", "title": "In-network provider coverage", "text": "Claims from in-network providers are eligible for standard coverage; out-of-network providers may be denied or down-paid.", "source": "built-in-policy"},
    ])
    return docs


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def percentile(values: List[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    k = (len(ordered) - 1) * pct
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return ordered[int(k)]
    return ordered[f] * (c - k) + ordered[c] * (k - f)
