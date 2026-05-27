# Legacy Migration Guide

1. Export legacy claims as CSV or JSON with claim number, line of business, provider, amount, and service date.
2. Validate without writing: `python -m api.migrations.runner --source legacy.csv --dry-run`.
3. Review reported validation errors and fix missing claim numbers.
4. Commit accepted rows: `python -m api.migrations.runner --source legacy.csv --commit`.
5. Use `/api/admin/bulk-export` for post-import reconciliation exports.
