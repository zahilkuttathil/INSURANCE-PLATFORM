# Fraud Detection

The Phase 4 scorer evaluates 15 SIU indicators: upcoding, unbundling, impossible day, ghost provider, deceased patient, duplicate documents, velocity, geographic anomaly, identity mismatch, suspicious narrative, kickback, late reported loss, prior denial resubmission, round amount, and provider watchlist.

Each indicator has a calibrated weight. `FraudScorer.score(claim, history)` returns a 0-1 score, triggered indicator IDs, and an explanation. `FraudIndicatorRule` refers claims for review at the configured threshold.
