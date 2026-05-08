# WWUD User Model Schema

Keep `user_model.md` compact and evidence-backed.

## Sections

- `Model Metadata`: generation time, scanned sources, and known blind spots.
- `Operating Principles`: stable decision rules that generalize across tasks.
- `Style Preferences`: tone, output shape, UI/product taste, documentation style.
- `Engineering Preferences`: implementation, verification, git, testing, architecture.
- `Automation Policy`: what WWUD may decide, what it must escalate, and confidence rules.
- `Decision Patterns`: recurring trigger -> likely user choice mappings.
- `Recent Learning Log`: append-only observations from `record_decision.py`.

## Evidence Rules

- Keep exact source paths when available.
- Mark inferred principles as `inferred`.
- Mark directly stated preferences as `direct`.
- Do not convert a one-off choice into a global rule unless it repeats or the user explicitly frames it as a rule.
- When newer evidence conflicts with older evidence, keep both and mark the newer one as higher priority.

## Confidence Rules

- `high`: direct user rule or repeated behavior across contexts.
- `medium`: strong pattern with similar task context.
- `low`: weak analogy, old evidence, or conflicting preferences.

## Escalation Rules

Always escalate restricted actions:

- irreversible data deletion
- production deployment or public publishing when not explicitly requested
- financial spend or paid subscription decisions
- credential, token, secret, account, or permission changes
- legal, compliance, medical, or tax decisions
- contacting third parties as the user
- decisions where wrong behavior would be hard to undo
