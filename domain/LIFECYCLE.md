# Rule Lifecycle Governance

1. Record each addition, modification, or deprecation in `RuleChangelog` with rationale, effective date, and source citations.
2. Submit the `RuleChange` to `GovernanceWorkflow.propose`.
3. Move through `review`, `approve`, and `make_effective` with reviewer/approver attribution.
4. Use `RuleMigration.plan` to re-evaluate or grandfather historical decisions when a rule version changes.
5. Retire rules only after approval/effective state and record the retiring approver.

State flow: proposed → reviewed → approved → effective → retired.
