"""Demo dataset seed CLI for Phase 4."""
from __future__ import annotations

import argparse
import asyncio
import random
import uuid
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from sqlalchemy import delete
from api.audit.logger import AuditLog, write_audit_log
from api.database.bootstrap import ensure_database
from api.database.session import get_sessionmaker
from api.models.claim import Claim
from api.models.customer import Customer
from api.models.mortgage_application import MortgageApplication
from api.models.payment import Payment
from api.models.policy import Policy
from api.models.underwriting_application import UnderwritingApplication

FIRST = ["Ava", "Mia", "Noah", "Liam", "Sophia", "Lucas", "Amara", "Ethan", "Priya", "Mateo"]
LAST = ["Johnson", "Patel", "Chen", "Garcia", "Smith", "Brown", "Singh", "Kim", "Nguyen", "Williams"]
DOMAINS = [("medical_professional", .60), ("dental", .15), ("auto", .10), ("pharmacy", .05), ("vision_medical", .05), ("life", .05)]
STATUSES = [("adjudicated", .40), ("paid", .30), ("pending", .20), ("denied", .10)]

def weighted(items):
    return random.choices([x for x, _ in items], weights=[w for _, w in items], k=1)[0]

async def seed(reset: bool = False) -> dict[str, int]:
    await ensure_database()
    factory = get_sessionmaker()
    async with factory() as session:
        if reset:
            for model in [AuditLog, Payment, Claim, Policy, UnderwritingApplication, MortgageApplication, Customer]:
                await session.execute(delete(model))
            await session.commit()
        customers = []
        for i in range(100):
            c = Customer(external_id=f"DEMO-CUST-{i:03d}", first_name=random.choice(FIRST), last_name=random.choice(LAST), email=f"demo{i}@example.com", date_of_birth=date(1945 + i % 55, (i % 12) + 1, (i % 27) + 1), city="Toronto" if i % 3 == 0 else "Seattle", country="CA" if i % 3 == 0 else "US")
            session.add(c); customers.append(c)
        await session.flush()
        policies = []
        for i in range(200):
            p = Policy(policy_number=f"DEMO-POL-{i:04d}", customer_id=random.choice(customers).id, domain=random.choice(["medical_professional", "dental", "auto", "property", "life", "mortgage"]), plan_type=random.choice(["standard", "plus", "premium"]), status="active", coverage_limit=Decimal(random.randint(10, 500)) * 1000)
            session.add(p); policies.append(p)
        await session.flush()
        claims = []
        for i in range(500):
            status = weighted(STATUSES)
            claimed = Decimal(random.randint(80, 12000))
            approved = claimed * Decimal("0.84") if status in {"adjudicated", "paid"} else (Decimal("0") if status == "denied" else None)
            cl = Claim(claim_number=f"DEMO-CLM-{i:05d}", domain=weighted(DOMAINS), policy_id=random.choice(policies).id, customer_id=random.choice(customers).id, status=status, decision="approved" if status in {"adjudicated", "paid"} else ("denied" if status == "denied" else None), claimed_amount=claimed, approved_amount=approved, paid_amount=approved if status == "paid" else None, service_date=date.today() - timedelta(days=random.randint(0, 365)), received_date=date.today() - timedelta(days=random.randint(0, 30)), provider_name=random.choice(["North Clinic", "Evergreen Dental", "City Auto", "Care Pharmacy"]))
            session.add(cl); claims.append(cl)
        await session.flush()
        for i in range(20):
            session.add(UnderwritingApplication(application_number=f"DEMO-UW-{i:04d}", customer_id=random.choice(customers).id, product_type=random.choice(["life", "disability", "critical_illness"]), status=random.choice(["received", "refer", "approved"]), requested_coverage=Decimal(random.randint(100, 1000)) * 1000))
        for i in range(30):
            value = Decimal(random.randint(350, 1200)) * 1000
            session.add(MortgageApplication(application_number=f"DEMO-MTG-{i:04d}", customer_id=random.choice(customers).id, status=random.choice(["received", "approved", "refer"]), requested_amount=value * Decimal("0.75"), property_value=value, down_payment=value * Decimal("0.25"), gross_debt_service=Decimal("0.32"), total_debt_service=Decimal("0.41"), loan_to_value=Decimal("0.75"), stress_test_rate=Decimal("0.0525")))
        paid_claims = [c for c in claims if c.status == "paid"]
        for i in range(50):
            c = random.choice(paid_claims or claims)
            amount = c.paid_amount or c.approved_amount or Decimal("100.00")
            session.add(Payment(claim_id=c.id, transaction_id=f"DEMO-PAY-{i:05d}", claim_number=c.claim_number, domain=c.domain, amount=amount, currency="USD", method="ach", status="settled", initiated_at=datetime.now(timezone.utc) - timedelta(days=random.randint(0, 30))))
        for i in range(120):
            c = random.choice(claims)
            await write_audit_log(session, actor=random.choice(["copilot-demo", "foundry-demo", "adjuster-demo"]), action=random.choice(["post", "put", "approve", "deny"]), resource_type="claims", resource_id=c.id, before=None, after={"status": c.status}, correlation_id=str(uuid.uuid4()))
        await session.commit()
        return {"customers": 100, "policies": 200, "claims": 500, "underwriting_applications": 20, "mortgage_applications": 30, "payments": 50, "audit_logs": 120}

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset", action="store_true")
    args = parser.parse_args()
    print(asyncio.run(seed(reset=args.reset)))

if __name__ == "__main__":
    main()
