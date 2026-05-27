"""Seed the development database with representative Phase 2 data."""
from __future__ import annotations
import asyncio
from datetime import date, timedelta
from decimal import Decimal
from sqlalchemy.ext.asyncio import AsyncSession
from api.database.bootstrap import ensure_database, seed_reference_data
from api.database.session import get_sessionmaker
from api.models.claim import Claim
from api.models.customer import Customer
from api.models.policy import Policy

DOMAINS = ["medical_professional", "medical_institutional", "pharmacy", "dental", "vision_benefit", "vision_medical", "life", "reimbursement", "mortgage"]
STATUSES = ["received", "in_review", "adjudicated", "approved", "denied", "needs_attention"]

async def seed() -> None:
    await ensure_database()
    factory = get_sessionmaker()
    async with factory() as session:
        await seed_reference_data(session)
        customers = []
        for i in range(10):
            c = Customer(external_id=f"CUST-{i:03d}", first_name=f"Test{i}", last_name="Customer", email=f"test{i}@example.com", city="Toronto", state="ON", country="CA")
            session.add(c); customers.append(c)
        await session.flush()
        policies = []
        for i in range(20):
            p = Policy(policy_number=f"POL-SEED-{i:03d}", customer_id=customers[i % len(customers)].id, domain=DOMAINS[i % len(DOMAINS)], plan_type="standard", status="active", effective_date=date.today()-timedelta(days=365), expiration_date=date.today()+timedelta(days=365), coverage_limit=Decimal("10000"), deductible=Decimal("250"), coverage_details={"in_network_providers":["Default Provider"]})
            session.add(p); policies.append(p)
        await session.flush()
        for i in range(50):
            p = policies[i % len(policies)]
            c = Claim(claim_number=f"CLM-SEED-{i:04d}", transaction_id=f"seed-{i}", domain=p.domain, policy_id=p.id, customer_id=p.customer_id, status=STATUSES[i % len(STATUSES)], decision="approved" if i % 6 == 3 else "denied" if i % 6 == 4 else None, claimed_amount=Decimal(100 + i), approved_amount=Decimal(80 + i) if i % 6 == 3 else None, service_date=date.today()-timedelta(days=i), received_date=date.today()-timedelta(days=i-1), provider_name="Default Provider", raw_extract_snapshot={"seed": True}, metadata_={})
            session.add(c)
        await session.commit()
        print("Seeded 10 customers, 20 policies, 50 claims, and reference/rule samples.")

if __name__ == "__main__":
    asyncio.run(seed())
