"""Fraud indicator catalog used by deterministic scoring."""
from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class FraudIndicator:
    id: str
    name: str
    description: str
    weight: float

FRAUD_INDICATORS: dict[str, FraudIndicator] = {
    'upcoding': FraudIndicator('upcoding', 'Upcoding', 'High-level service billed for low-acuity diagnosis.', 0.12),
    'unbundling': FraudIndicator('unbundling', 'Unbundling', 'Component services billed separately when normally bundled.', 0.10),
    'impossible_day': FraudIndicator('impossible_day', 'Impossible day', 'More than physically plausible units in one day.', 0.12),
    'ghost_provider': FraudIndicator('ghost_provider', 'Ghost provider', 'Provider identity is inactive, invalid, or on exclusion list.', 0.10),
    'deceased_patient': FraudIndicator('deceased_patient', 'Deceased patient', 'Service date occurs after recorded date of death.', 0.10),
    'duplicate_documents': FraudIndicator('duplicate_documents', 'Duplicate documents', 'Same document hash appears in prior submissions.', 0.06),
    'velocity': FraudIndicator('velocity', 'Claim velocity', 'Unusually high submission count in a short window.', 0.08),
    'geographic_anomaly': FraudIndicator('geographic_anomaly', 'Geographic anomaly', 'Provider/member geography is implausible for service.', 0.06),
    'identity_mismatch': FraudIndicator('identity_mismatch', 'Identity mismatch', 'Member identifiers conflict across documents.', 0.08),
    'suspicious_narrative': FraudIndicator('suspicious_narrative', 'Suspicious narrative', 'Narrative contains staged or template-like loss terms.', 0.05),
    'kickback': FraudIndicator('kickback', 'Kickback risk', 'Referral or compensation pattern suggests inducement.', 0.09),
    'late_reported_loss': FraudIndicator('late_reported_loss', 'Late reported loss', 'Loss reported after an unusual delay.', 0.04),
    'prior_denial_resubmission': FraudIndicator('prior_denial_resubmission', 'Prior denial resubmission', 'Claim resembles a recently denied submission.', 0.05),
    'round_amount': FraudIndicator('round_amount', 'Round amount', 'Large round-dollar amount without item detail.', 0.03),
    'provider_watchlist': FraudIndicator('provider_watchlist', 'Provider watchlist', 'Provider appears on internal/SIU watchlist.', 0.12),
}
