"""Fraud score computation."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from domain.rules.utils import amount, code, get_value, lines
from .indicators import FRAUD_INDICATORS

@dataclass(frozen=True)
class FraudScore:
    score: float
    indicators: list[str]
    explanation: str


def _as_date(v: Any) -> date | None:
    if isinstance(v, datetime):
        return v.date()
    if isinstance(v, date):
        return v
    if isinstance(v, str) and len(v) >= 10:
        try:
            return date.fromisoformat(v[:10])
        except ValueError:
            return None
    return None


class FraudScorer:
    def score(self, claim: Any, history: list[Any] | None = None) -> FraudScore:
        history = history or []
        triggered: set[str] = set()
        claim_lines = lines(claim)
        codes = {str(code(l) or '').upper() for l in claim_lines}
        diagnoses = {str(d).upper() for d in (get_value(claim, 'diagnosis_codes', []) or [])}
        if '99215' in codes and diagnoses & {'Z00.00', 'J00'}:
            triggered.add('upcoding')
        if {'11042', '97597'} <= codes:
            triggered.add('unbundling')
        units_by_day: dict[str, Decimal] = {}
        for line in claim_lines:
            day = str(get_value(line, 'service_date', ''))[:10]
            units_by_day[day] = units_by_day.get(day, Decimal('0')) + Decimal(str(get_value(line, 'units', 1)))
        if any(units > 24 for units in units_by_day.values()) or get_value(claim, 'impossible_day', False):
            triggered.add('impossible_day')
        provider = get_value(claim, 'billing_provider', get_value(claim, 'provider', {}))
        if get_value(provider, 'inactive', False) or get_value(provider, 'excluded', False) or get_value(claim, 'ghost_provider', False):
            triggered.add('ghost_provider')
        dod = _as_date(get_value(claim, 'member_date_of_death', get_value(get_value(claim, 'member', {}), 'date_of_death', None)))
        service_dates = [_as_date(get_value(l, 'service_date')) for l in claim_lines]
        if dod and any(sd and sd > dod for sd in service_dates):
            triggered.add('deceased_patient')
        doc_hash = get_value(claim, 'document_hash')
        if doc_hash and any(get_value(h, 'document_hash') == doc_hash for h in history):
            triggered.add('duplicate_documents')
        if get_value(claim, 'claims_last_24h', 0) >= 5 or len(history) >= 10:
            triggered.add('velocity')
        if get_value(claim, 'distance_miles', 0) and Decimal(str(get_value(claim, 'distance_miles'))) > 500:
            triggered.add('geographic_anomaly')
        if get_value(claim, 'identity_mismatch', False) or get_value(claim, 'member_id') != (get_value(claim, 'document_member_id', get_value(claim, 'member_id'))):
            triggered.add('identity_mismatch')
        narrative = str(get_value(claim, 'narrative', '')).lower()
        if any(term in narrative for term in ['staged', 'copy paste', 'template accident', 'urgent cash']):
            triggered.add('suspicious_narrative')
        if get_value(claim, 'referral_fee', False) or get_value(claim, 'kickback_signal', False):
            triggered.add('kickback')
        loss_date = _as_date(get_value(claim, 'loss_date'))
        reported = _as_date(get_value(claim, 'reported_date', get_value(claim, 'submitted_at')))
        if loss_date and reported and (reported - loss_date).days > 30:
            triggered.add('late_reported_loss')
        if get_value(claim, 'prior_denial_match', False) or any(get_value(h, 'outcome') == 'denied' and get_value(h, 'similarity', 0) >= 0.9 for h in history):
            triggered.add('prior_denial_resubmission')
        total = amount(get_value(claim, 'total_billed', get_value(claim, 'amount', 0)))
        if total >= Decimal('1000') and total % Decimal('100') == 0 and len(claim_lines) <= 1:
            triggered.add('round_amount')
        if get_value(provider, 'watchlist', False) or get_value(claim, 'provider_watchlist', False):
            triggered.add('provider_watchlist')
        score = min(1.0, sum(FRAUD_INDICATORS[i].weight for i in triggered))
        ordered = sorted(triggered)
        explanation = 'No fraud indicators detected' if not ordered else 'Triggered: ' + ', '.join(FRAUD_INDICATORS[i].name for i in ordered)
        return FraudScore(round(score, 4), ordered, explanation)
