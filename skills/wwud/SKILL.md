---
name: wwud
description: What Would User Do decision modeling and preference learning. Use when Codex must infer how the user would decide, approve, prioritize, reject, phrase, scope, or trade off an option in automations, external approvals, AI workflow checkpoints, creative judgment, product/design/code choices, or any task where the user would normally make a choice but is not immediately present. Also use after the user makes a notable choice or correction so the decision model can learn from it.
---

# WWUD

WWUD means "What Would User Do". Use it to make user-aligned decisions from evidence, not vibes.

The skill has two modes:

- **Decide**: infer the choice the user would most likely make now.
- **Learn**: record a new user preference, correction, or decision pattern for future use.

## Safety Boundary

Do not treat WWUD as user authorization.

Escalate to the user instead of deciding when the action is irreversible, spends money, changes legal/compliance posture, exposes secrets, deletes data, publishes externally, contacts people as the user, or has low confidence with high impact.

When deciding without escalation, include an audit note with:

- `decision`
- `confidence`: high, medium, or low
- `evidence`: concise bullets from known preferences or recent behavior
- `risk`: what could be wrong
- `fallback`: what to do if the decision is rejected

## Workflow

1. Classify the decision.
   - **Routine**: style, wording, ordering, small implementation choice, low-risk automation step.
   - **Material**: architecture, product behavior, public output, non-trivial workflow, approval, cost/time commitment.
   - **Restricted**: irreversible, external, financial, credential, deletion, legal, compliance, or privacy-sensitive.

2. Load the user model.
   - Read `references/user_model.md` if it exists.
   - If the model is missing or stale, run:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/wwud/scripts/bootstrap_user_model.py"
```

3. Gather task-local evidence.
   - Prefer the user's latest words over older profile data.
   - Prefer repeated behavior over one-off phrasing.
   - Prefer concrete choices, corrections, commits, approvals, rejected alternatives, and scope constraints.

4. Decide or escalate.
   - Decide directly for routine choices when confidence is medium or high.
   - Decide with a short audit note for material choices when confidence is high and the action remains reversible.
   - Ask the user for restricted choices or material choices with low confidence.

5. Learn from the outcome.
   - When the user confirms, corrects, rejects, or chooses between options, append the observation:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/wwud/scripts/record_decision.py" \
  --decision "short description" \
  --chosen "what the user chose" \
  --rejected "what was not chosen" \
  --principle "generalized preference" \
  --evidence "verbatim or summarized evidence"
```

## Decision Heuristics

Use these default weights unless `references/user_model.md` says otherwise:

- The user values execution over abstract advice. Prefer file-level, repo-specific, testable actions.
- The user dislikes scope drift. Keep changes narrow unless the request explicitly asks for a full architecture or full delivery.
- The user expects evidence before diagnosis. Inspect code, logs, state, artifacts, and real behavior before explaining.
- The user prefers atomic commits. Stage and commit only the current task unless they explicitly ask for full staging.
- The user prefers UI restraint. Add less visible UI, fewer explanatory words, and more intuitive controls.
- The user corrects boundaries precisely. Treat corrections as stronger evidence than earlier assumptions.
- The user often wants end-to-end completion once execution starts. Avoid stopping at a proposal after they say to continue, fix, execute, or complete.

## Output Shape

For direct use in an automation, return structured text:

```text
decision: ...
confidence: high|medium|low
evidence:
- ...
risk: ...
fallback: ...
learn: optional observation to record
```

For conversational use, keep the answer concise and natural, but still expose confidence and the key reason when the choice is non-obvious.

## Resources

- `references/user_model.md`: generated and manually appendable user model.
- `references/model_schema.md`: schema for maintaining the user model.
- `scripts/bootstrap_user_model.py`: scan local Codex memory/history sources and regenerate the initial model.
- `scripts/record_decision.py`: append a new learning event and update the model's decision log.
