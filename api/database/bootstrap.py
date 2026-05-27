"""Database bootstrap helpers used by tests, dev startup, and seed scripts."""
from __future__ import annotations

import asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.config import get_settings
from api.database.base import Base
from api.database.session import get_engine
import api.models  # noqa: F401
import api.audit.logger  # noqa: F401
import api.jobs.models  # noqa: F401
from api.models.rule import Rule
from api.models.reference_code import ReferenceCode

_schema_ready = False

DEFAULT_RULES = [
    ("MED-COV-001", "medical_professional", "coverage", "Provider must be in-network", 10),
    ("MED-DUP-001", "medical_professional", "duplicate_billing", "Deny duplicate same-day service lines", 20),
    ("MED-NCCI-001", "medical_professional", "bundling", "NCCI bundling edit review", 25),
    ("MED-NEC-001", "medical_professional", "medical_necessity", "Diagnosis support required", 30),
    ("LIFE-CONTEST-001", "life", "compliance", "Life contestability review/deny", 5),
    ("OSFI-B20-001", "mortgage", "compliance", "OSFI B-20 GDS/TDS/LTV/MQR", 5),
    ("PAY-DED-001", "payment", "payment", "Deductible calculation", 50),
    ("PAY-COIN-001", "payment", "payment", "Coinsurance calculation", 55),
    ("PAY-OOP-001", "payment", "payment", "Out-of-pocket maximum", 60),
]

REFERENCE_SAMPLES = [
    ("icd10", "E11.9", "Type 2 diabetes mellitus without complications"),
    ("icd10", "I10", "Essential hypertension"),
    ("icd10", "S83.511A", "Sprain of anterior cruciate ligament"),
    ("cpt", "99213", "Established patient office visit"),
    ("cpt", "11042", "Debridement, subcutaneous tissue"),
    ("cpt", "97597", "Debridement open wound"),
    ("ndc", "0002-8215-01", "Sample NDC product"),
]

async def ensure_database() -> None:
    """Create tables for SQLite test/dev runs. Real prod should use Alembic."""
    global _schema_ready
    if _schema_ready:
        return
    settings = get_settings()
    if settings.is_sqlite:
        engine = get_engine(settings)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    _schema_ready = True

async def seed_reference_data(session: AsyncSession) -> None:
    """Idempotently seed built-in rule and reference-code rows."""
    await ensure_database()
    if (await session.scalar(select(Rule.id).limit(1))) is None:
        for name, domain, category, description, priority in DEFAULT_RULES:
            session.add(Rule(rule_name=name, domain=domain, condition_field=category, action="evaluate", severity="medium", description=description, enabled=True, priority=priority, config={}))
    if (await session.scalar(select(ReferenceCode.id).limit(1))) is None:
        for system, code, desc in REFERENCE_SAMPLES:
            session.add(ReferenceCode(code_system=system, code=code.upper(), short_description=desc, long_description=desc, category="sample", is_active=True, metadata_={}))
    await session.commit()

def reset_bootstrap_state() -> None:
    global _schema_ready
    _schema_ready = False
