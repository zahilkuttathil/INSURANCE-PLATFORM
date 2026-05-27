"""Templated business reason strings by rule/category."""
from __future__ import annotations

EXPLANATION_TEMPLATES = {
    "generic": {
        "summary": "{rule_id} returned {decision}: {reason}.",
        "details": "The {category} rule evaluated the submitted claim context and produced {decision}.",
        "recommendations": ["Review the rule result metadata and supporting claim evidence."],
        "citations": ["Domain rules catalog"],
    },
    "osfi_b20": {
        "summary": "OSFI B-20 mortgage ratios resulted in {decision}.",
        "details": "GDS of {gds_pct}% and TDS of {tds_pct}% were compared with OSFI thresholds of 39% and {tds_limit_pct}%; LTV was {ltv_pct}%.",
        "recommendations": ["Reduce housing costs or other debt.", "Increase down payment if LTV exceeds the product limit."],
        "citations": ["OSFI Guideline B-20 Residential Mortgage Underwriting Practices"],
    },
    "in_network": {
        "summary": "Provider network status resulted in {decision}.",
        "details": "The billing provider was evaluated against plan network participation terms. {reason}.",
        "recommendations": ["Confirm provider participation or route to out-of-network benefits."],
        "citations": ["Member Certificate of Coverage network provisions"],
    },
    "prior_auth": {
        "summary": "Prior authorization check resulted in {decision}.",
        "details": "Services requiring utilization-management approval were checked against authorization evidence. {reason}.",
        "recommendations": ["Request prior authorization documentation from the provider."],
        "citations": ["CMS Medicare Managed Care Manual prior authorization concepts"],
    },
    "experimental": {
        "summary": "Experimental procedure exclusion resulted in {decision}.",
        "details": "Procedure codes were compared with investigational-service exclusions. {reason}.",
        "recommendations": ["Submit clinical evidence or select a covered alternative service."],
        "citations": ["Medical policy investigational exclusions / CMS LCD concepts"],
    },
    "hipaa_minimum": {
        "summary": "HIPAA minimum necessary audit resulted in {decision}.",
        "details": "Disclosed fields were compared to the minimum necessary field set. {reason}.",
        "recommendations": ["Remove non-essential PHI fields before disclosure."],
        "citations": ["HIPAA 45 CFR 164.502(b)", "HIPAA 45 CFR 164.514(d)"],
    },
    "ncci": {
        "summary": "NCCI bundling analysis resulted in {decision}.",
        "details": "Procedure-to-procedure edit pairs were checked for permitted modifiers. {reason}.",
        "recommendations": ["Review modifier 59 or correct bundled procedure billing."],
        "citations": ["CMS National Correct Coding Initiative PTP edit tables"],
    },
    "auto_total_loss": {
        "summary": "Auto total-loss threshold resulted in {decision}.",
        "details": "The damage-to-ACV ratio was {damage_ratio_pct}%, compared with a 75% total-loss trigger.",
        "recommendations": ["Route to total-loss handling if threshold is met."],
        "citations": ["State total-loss threshold statutes and auto physical-damage practice"],
    },
}
