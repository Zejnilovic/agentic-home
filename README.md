# agentic-home

A kit for your home folder: skills you want in every project on your machine, installed and kept up to date by [agd](https://github.com/Zejnilovic/agd).

```bash
agd --home init
```

To update it later:

```bash
agd --home update
```

The files land in `~/.claude/`, and a file you already have at the same path is left alone. See [Install for every project](https://zejnilovic.github.io/agd/guides/home/).

Copilot in VS Code finds them there. Copilot CLI doesn't load `~/.claude/`, so if `copilot skill list` doesn't show them, [point it there once](https://zejnilovic.github.io/agd/guides/home/#copilot-cli):

```bash
copilot skill add ~/.claude/skills
```

## What's in it

| Pack | What it does |
|---|---|
| `kit-authoring` | A skill that guides an agent through creating a kit: its purpose, packs, files, `agd check`, a trial install and the release. |
| `aquasec-triage` | A skill that investigates the issues opened by the [AquaSec scan workflow](https://github.com/AbsaOSS/organizational-workflows/blob/master/.github/workflows/aquasec-scan.yml): checks each finding against the code, decides whether it is real, a false positive or already fixed, suggests a fix, and drafts an evidence comment for the issue. |
| `agent-setup-audit` | A skill that audits the skills, agents and instruction files Claude Code and GitHub Copilot load from your home folder and the current project, and flags duplicates, overlaps, contradictions and obsolete files, with a suggested fix for each. |

## Changes

[CHANGELOG.md](CHANGELOG.md) lists what's coming, and each release's notes are on [its GitHub release](https://github.com/Zejnilovic/agentic-home/releases).

## License

[MIT](LICENSE)
