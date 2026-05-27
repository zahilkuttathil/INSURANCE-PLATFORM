"""ORM model registry.

Importing this module registers every ORM class with the declarative `Base`
metadata so Alembic autogenerate (and `create_all` in tests) sees them.
"""

from api.models.claim import Claim
from api.models.claim_document import ClaimDocument
from api.models.claim_line_item import ClaimLineItem
from api.models.customer import Customer
from api.models.document_needs_attention import DocumentNeedsAttention
from api.models.mortgage_application import MortgageApplication
from api.models.payment import Payment
from api.models.policy import Policy
from api.models.reference_code import ReferenceCode
from api.models.rule import Rule
from api.models.rule_execution import RuleExecution
from api.models.underwriting_application import UnderwritingApplication
from api.models.tenant import ApiKey, Tenant

__all__ = [
    "Claim",
    "ClaimDocument",
    "ClaimLineItem",
    "Customer",
    "DocumentNeedsAttention",
    "MortgageApplication",
    "Payment",
    "Policy",
    "ReferenceCode",
    "Rule",
    "RuleExecution",
    "UnderwritingApplication",
    "ApiKey",
    "Tenant",
]
