# Changelog

What changed in agentic-home. The next version's changes are collected here; each released version's notes, including manual steps, are on its GitHub release, linked below. To see what an update would change, run `agd --home status`.

Version numbers: **major** when something is renamed or removed and existing installs need manual changes, **minor** for new skills, agents or rules, **patch** for wording and fixes.

A bullet can end with the issues it touches: `(#12)` means this release fixes #12, `(ref #20)` means a related change that leaves #20 open, and they combine as `(ref #20, ref #11, #12)`. When the release is out, each issue gets a comment, and the fixed ones are closed.

## 0.2.2 (unreleased)

- New pack `agent-setup-audit`: a skill that audits the skills, agents and instruction files Claude Code and GitHub Copilot load from your home folder and the current project. It flags same-name copies and says which one runs, overlaps, contradicting rules and obsolete files, with a suggested fix for each, and changes nothing until you pick. Add it with `agd --home add agent-setup-audit`.
- `aquasec-triage`: no more Jira. Low severity is never a reason to suggest a suppression: a real mistake gets "fix" at any severity, and a suppression is suggested only for a deliberate setting or a finding nothing in the repository reaches.

## Released

- [0.2.1](https://github.com/Zejnilovic/agentic-home/releases/tag/v0.2.1) (2026-11-30)
- [0.2.0](https://github.com/Zejnilovic/agentic-home/releases/tag/v0.2.0) (2026-11-30)
- [0.1.1](https://github.com/Zejnilovic/agentic-home/releases/tag/v0.1.1) (2026-11-01)
- [0.1.0](https://github.com/Zejnilovic/agentic-home/releases/tag/v0.1.0) (2026-11-01)
