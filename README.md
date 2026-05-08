# WWUD Skill

WWUD means **What Would User Do**.

This Codex skill helps an AI agent make user-aligned decisions when a workflow needs a choice, approval, prioritization, rejection, phrasing decision, scope tradeoff, or creative/product judgment and the user is not immediately present.

It is designed for automations such as:

- human-in-the-loop approval queues
- AI workflow checkpoints
- product/design/code tradeoff decisions
- recurring tasks that need consistent user-style judgment
- learning from user corrections, approvals, and rejected alternatives

WWUD is not an authorization bypass. The skill explicitly escalates irreversible, financial, legal, credential, deletion, privacy-sensitive, external publishing, and other high-impact decisions back to the user.

## Install

Install directly from this GitHub repo with the Codex skill installer:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo Jamailar/wwud-skill \
  --path skills/wwud
```

Then restart Codex so it can discover the new skill.

You can also install from the GitHub tree URL:

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --url https://github.com/Jamailar/wwud-skill/tree/main/skills/wwud
```

## Initialize Your User Model

After installation, bootstrap the local user model from your own Codex memory files:

```bash
python3 ~/.codex/skills/wwud/scripts/bootstrap_user_model.py
```

This writes:

```text
~/.codex/skills/wwud/references/user_model.md
```

The generated model stays local. Do not commit it if it contains private preferences, paths, or chat-derived observations.

## Learn From New Decisions

When the user confirms, corrects, rejects, or chooses between options, record a learning event:

```bash
python3 ~/.codex/skills/wwud/scripts/record_decision.py \
  --decision "approval queue layout" \
  --chosen "single current-item queue" \
  --rejected "list/detail split view" \
  --principle "For approval flows, prefer a focused single-item queue when the user asks to remove split views." \
  --evidence "User said to cancel split columns and automatically advance to the next approval item." \
  --confidence high
```

## Repository Layout

```text
skills/wwud/
  SKILL.md
  agents/openai.yaml
  references/model_schema.md
  references/user_model.example.md
  scripts/bootstrap_user_model.py
  scripts/record_decision.py
```

## Decision Output Shape

WWUD produces auditable decisions:

```text
decision: ...
confidence: high|medium|low
evidence:
- ...
risk: ...
fallback: ...
learn: optional observation to record
```

## License

MIT
