# API Security

Phase 4 adds OWASP-oriented hardening: global security headers, per-route rate limits, CSRF protection for cookie-auth write flows, centralized string sanitization, JWT audience/scope enforcement, and startup secret-name scanning. Secrets stay in environment or Key Vault; values are never logged.

Threat model: untrusted web/API clients, compromised bearer tokens, injection payloads, replay/CSRF attempts, noisy agents, and audit tampering. Mitigations map to OWASP Top 10: access control via `@agent_only`, injection validation, security logging/audit, secure headers, rate limits, and health checks without sensitive data.
