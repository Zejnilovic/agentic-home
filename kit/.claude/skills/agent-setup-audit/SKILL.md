---
name: agent-setup-audit
description: Audit the skills, agents and instruction files that Claude Code and GitHub Copilot load from your home folder and the current project, and flag the ones that are duplicate, overlapping, contradictory or obsolete, with a suggested fix for each. Use when asked to review, clean up, deduplicate or check skills, agents or agent instructions.
---

<!-- From agentic-home. Kit updates replace this file except a "## This project" section at the end, which belongs to the project. Edit nothing else. -->

# Agent setup audit

Find what in the user's agent setup is loaded twice, says the opposite of something else, or no longer fits. This is read-only: change nothing until the user picks findings to fix.

## Where the tools look

Run from the project's root. In the home folder itself there is no project: audit the personal files only. If the project is a kit source (it has a `packs.txt`), audit the setup it uses itself, not the kit it publishes, and say so.

| What | Personal | Project |
|---|---|---|
| Skills | `~/.claude/skills/`, `~/.copilot/skills/`, `~/.agents/skills/` | `.claude/skills/`, `.github/skills/`, `.agents/skills/`, and `<subfolder>/.claude/skills/` |
| Agents | `~/.claude/agents/`, `~/.copilot/agents/` | `.claude/agents/`, `.github/agents/` |
| Instructions | `~/.claude/CLAUDE.md`, `~/.claude/rules/`, `~/.copilot/copilot-instructions.md`, `~/.copilot/instructions/` | `CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `.claude/rules/`, `AGENTS.md`, `.github/copilot-instructions.md`, `.github/instructions/` |
| Legacy commands | `~/.claude/commands/` | `.claude/commands/` |

Which copy wins when two share a name:

- **Claude Code skills:** managed, then personal, then project. A personal skill hides the project's skill of the same name. A skill also hides a legacy command of the same name.
- **Claude Code agents:** managed, then the `--agents` flag, then project, then personal, then plugin. Here the project's agent wins.
- **Plugin skills** are named `<plugin>:<skill>`, so they never clash by name, but they can do the same job. Take them from the skill list your tool shows you, not from `~/.claude/plugins/`, which can also hold plugins that aren't installed. To read one's body, find its folder by name under `~/.claude/plugins/`.
- **Copilot** doesn't document which copy wins. Treat any same-name pair it loads as a problem.
- **Instructions** don't override each other: every file that applies is loaded, so two rules that disagree both reach the agent.
- **Nested `<subfolder>/.claude/skills/`** load only once the agent works on files in that subfolder. Agents in subfolders aren't documented as loaded: leave them out.

## Steps

1. **List the files**:

   ```bash
   {
     for d in ~/.claude/skills ~/.copilot/skills ~/.agents/skills .claude/skills .github/skills .agents/skills; do
       [ -d "$d" ] && find "$d" -name SKILL.md
     done
     for d in ~/.claude/agents ~/.claude/commands ~/.claude/rules ~/.copilot/agents ~/.copilot/instructions \
              .claude/agents .claude/commands .claude/rules .github/agents .github/instructions; do
       [ -d "$d" ] && find "$d" -name '*.md'
     done
     find . \( -name node_modules -o -name .git \) -prune -o -path '*/.claude/skills/*/SKILL.md' -print | grep -v '^\./\.claude/'
     ls ~/.claude/CLAUDE.md ~/.copilot/copilot-instructions.md CLAUDE.md .claude/CLAUDE.md CLAUDE.local.md AGENTS.md .github/copilot-instructions.md 2>/dev/null
   } | sort -u
   ```

   Add the plugin skills from your own skill list, the files that instruction files import with `@<path>`, and any memory your tool loads for this project, such as Claude Code's `MEMORY.md` index and the memories it links. If there are more than 80 files, report the count per folder and ask which part to audit.

2. **Note for each file**: its kind (skill, agent, instructions, legacy command), personal or project, the `name` and `description` from its frontmatter, and who owns it:
   - **a kit**: a first-line comment such as `<!-- From agentic-defaults ... -->`. Kit updates overwrite it, except the parts the comment names.
   - **claude.ai**: under `~/.claude/skills/synced/`. Change it in claude.ai, not on disk.
   - **a plugin**: change it by disabling the plugin.
   - **the user**: everything else.

3. **Same name.** Group skills by name and agents by name. For each group, say which copy each tool uses (see "Which copy wins"). Compare the copies: identical copies are a **duplicate**; different copies mean one is **hidden**, and the user may not know which one runs.

4. **Overlap.** Compare the descriptions of skills, and of agents, with different names. Two that would both match the same request **overlap**. Read the bodies only for those pairs, at most 10 pairs. Skip a pair where one file sends the work to the other, such as a command that starts an agent or a skill that tells the agent to use another skill: that overlap is deliberate. Mark a pair you could compare only by description as unverified.

5. **Contradictions.** Read the instruction files and the skills and agents that load with them. Look for rules (always, never, must, don't, only) on the same subject: commits and pushes, tests, branches, formatting, language, models, which tool to use. A **contradiction** is two rules that can't both be followed in one situation, from files that load together. These are not contradictions: a project rule that narrows a personal one for that project, and two rules where one file says which applies, such as "the rules in this file are the ones that apply here".

6. **Obsolete.** Flag a file that:
   - names a file, folder, script, skill or agent that doesn't exist: check each path, and each name against step 1's list;
   - tells the agent to run a tool that isn't installed (`command -v <tool>`);
   - is about a framework, language or service the project doesn't use (project files only; check its manifests);
   - is a legacy command hidden by a skill of the same name;
   - has no description, or a description over 1,536 characters, which Claude Code cuts;
   - comes from a kit with an update waiting: run `agd status` in the project and `agd --home status`, if `command -v agd` finds it. If it says there is no `.agd.lock`, agd didn't install those files: skip this check.

   Every listed skill costs context: Claude Code fits skill descriptions into 1% of the context window and drops the descriptions of the least-used skills first when they don't fit. Say so when you suggest removing one of two overlapping skills.

7. **Report**, then stop. Change files only for the findings the user picks:
   - Don't edit files owned by claude.ai or a plugin; say where to change them instead.
   - In a kit's file, change only the parts its first-line comment gives to the project, such as a `## This project` section. To drop a whole pack, use `agd remove <pack>` (`agd --home remove <pack>` for personal files).
   - Before deleting anything, list the exact paths and wait for a yes.

## Stop and report

- **No skills, agents or instruction files found:** say so and stop.
- **A file you can't read** (permissions, a managed system folder): list it as not checked and go on.
- **More than 80 files:** stop after step 1 and ask which part to audit.

## Report

1. **Inventory:** the number of skills, agents and instruction files, personal and project, and per owner.
2. **Findings**, at most 15, contradictions first, then hidden copies, obsolete files, duplicates and overlaps. For each:
   - the kind and the files, with personal or project and the owner;
   - the evidence: the two names, or the conflicting lines quoted with `file:line`;
   - what happens now: which copy runs, or which rule an agent may follow;
   - the fix: delete, merge into another file, reword, move to the project's own section, update the kit, or disable the plugin.
3. **Not checked:** files you couldn't read, and findings over the limit, by count.
