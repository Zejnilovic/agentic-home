---
name: aquasec-triage
description: Investigate the GitHub issues that the AquaSec scan from AbsaOSS/organizational-workflows opens, labelled type:aquasec with titles starting with the severity, such as SEC:HIGH. Checks each finding against the code, decides whether it is real, a false positive or already fixed, suggests a fix, and drafts an evidence comment for the issue. Use when asked to triage, investigate or explain AquaSec or security-scan issues in a repository.
---

<!-- From agentic-home. Kit updates replace this file except a "## This project" section at the end, which belongs to the project. Edit nothing else. -->

# AquaSec issue triage

The AquaSec scan (the reusable workflow `aquasec-scan.yml` in AbsaOSS/organizational-workflows) turns each finding into a GitHub issue that says only what the scanner saw. Check each finding against the code, decide what it means for this repository, and write that down on the issue.

## How the scan treats its issues

- Every issue it manages starts with a hidden `<!--secmeta ... -->` block. A `type=parent` issue (label `epic`, title `Security Alert – <rule>`) groups the `type=child` issues of one rule, one child per occurrence. You triage children.
- Each scan rewrites the body and title of the issues it matches, parents included. **Never edit an issue body: your analysis goes in a comment.**
- The scan closes a child when its finding is gone and reopens it when the finding returns. Don't close or reopen issues yourself.
- For `pipelineMisconfigurations`, `iacMisconfigurations` and `secrets`, the line number is part of the issue's identity. An unrelated edit that moves the line closes the issue and opens a new one, and comments and labels stay on the old one. Step 3 looks for that earlier work.
- Waivers belong to the team: the label `sec:false-positive` or `sec:suppression` on the child. You recommend one, with the reason in your comment; you don't add the label. If the `aquasec-suppress` skill is available, the user runs it to prepare the request for the security team.

## Steps

1. **Pick the issues.** Take what the user named: an issue, a rule issue, or the whole repository. For one child issue, go to step 2. Otherwise list numbers and titles only; bodies come in step 2:

   ```bash
   gh issue list --label type:aquasec --state open --limit 500 --json number,title
   ```

   For a rule issue, add `--search '"rule_id=<rule>"'` to list its children. Skip titles starting with `Security Alert – `: those are rule issues. Child titles start with the severity, `[SEC:CRITICAL]` to `[SEC:LOW]`. Take at most 10 children per run, highest severity first, keeping children with the same title together.

2. **Read each issue**, with its comments:

   ```bash
   gh issue view <number> --json body,comments
   ```

   If it already has a comment starting with `<!-- aquasec-triage alert_hash=<its alert hash> -->`, skip it unless the user asks to redo it. The alert hash is on the body's `Alert hash` line.

   From the body take the rule, severity, category, file link, lines, and for `vulnerabilities` the package, installed version and fixed version. The parent adds the advisory URL and references. "Reachable" is AquaSec's reachability result for `vulnerabilities`: a hint to check, not proof. Ignore it for other categories.

3. **Look for earlier work** on the same rule, including closed issues:

   ```bash
   gh issue list --label type:aquasec --state all --search '"rule_id=<rule>"' --json number,state,title,body,labels,comments
   ```

   Ignore the rule issue in the results. If an earlier triage comment or waiver label covers the same file and code, and the code hasn't changed, reuse its verdict and link that issue. Note open duplicates: children with the same rule, file and description.

4. **Read the code.** Work in a checkout of the issue's repository, and fetch first: you judge the default branch as it is now, and your links cite that commit's SHA. If the file link holds a commit SHA, compare that version with now; if it holds a branch name, the line may have moved, so find the code by the description (job, step, package or call). Cite the lines you read, not the scanner's. Read the whole step and job for a workflow, the function for code, the resource for infrastructure, and the manifest and lockfile for a dependency. If the flagged code is gone or already changed to fix it, the verdict is **already fixed**.

5. **Investigate by category.**
   - **`vulnerabilities`**: Check the version the lockfile resolves now; at or above a fixed version means already fixed. Find which dependency brings the package in, with the package manager's tree (for example `npm ls <package>`, `mvn dependency:tree`, `gradle dependencyInsight --dependency <name>`), and whether it ships at runtime or only for build, test or development. Read the advisory for the vulnerable function, feature or setting; if it is unavailable, use the parent's references and the fixed version's release notes. Search the code for that use, and for a framework feature, its packages, configuration and entry files. Example: a denial of service in server-side rendering doesn't reach an app that renders only in the browser. Fix: the smallest upgrade to a fixed version, in the same major version when one exists; for a transitive package, upgrade the dependency that brings it in, else pin it with the package manager's override. When the package requires exact versions of sibling packages (its peer dependencies in the lockfile), upgrade them together. Check the release notes for breaking changes.
   - **`sast`**: Read the flagged line and its function. Trace the value the rule is about back to where it comes from. A rule that matched a name such as `token` or `password` while the value is a constant, a count or a setting name is a false positive.
   - **`pipelineMisconfigurations`** (GitHub Actions): An expression `${{ ... }}` inside `run:` is pasted into the script before it runs. It is injectable when its context ends in `body`, `default_branch`, `email`, `head_ref`, `label`, `message`, `name`, `page_name`, `ref` or `title` and an outsider can trigger the event: pull requests from forks, issues, comments. Values only maintainers control are not a risk. Fix: set the expression as an intermediate variable under the step's `env:` and use `"$VAR"` in the script. An expression passed through `with:` to an action is not a script itself: read the action's `action.yml` and the scripts that use that input, up to where the value is used; an `${{ inputs.<name> }}` inside a `run:` there is the same injection. Echoing a variable is real only when it can hold a secret, a token or untrusted input; GitHub masks registered secrets in logs, but its docs say redaction is not guaranteed. Echoing a computed value such as a score or version is a false positive. An echo into `$GITHUB_OUTPUT` or `$GITHUB_ENV` writes a file, not the log; judge it by where that value is used next.
   - **`iacMisconfigurations`** (Terraform, Dockerfiles, Kubernetes): Is the file deployed, or an example, test or local-development file? Is the setting deliberate, such as outbound internet access for a function that calls public APIs? Say what is exposed and to whom. Follow the project's own rules for infrastructure changes.
   - **`secrets`**: Never copy the value into a comment, the report or a command. Decide whether it is a real credential or a test fixture, example or placeholder. If it may be real, stop: see "Stop and report".

6. **Decide** one verdict per child:
   - **fix**: a real mistake that this repository can reach. Fix it at any severity.
   - **deliberate**: the code does what the rule flags on purpose, and that is correct here, such as outbound internet access a function needs. Candidate for `sec:suppression`.
   - **not reachable**: the finding is correct, but nothing here reaches it (feature unused, development-only, input only maintainers control). Candidate for `sec:suppression`; when a cheap fix exists, such as a patch upgrade, suggest the fix instead.
   - **false positive**: the scanner is wrong about this code. A vulnerable version that is really installed is never a false positive, even when unused. Candidate for `sec:false-positive`.
   - **already fixed**: the next scan should close the issue.
   - **needs a person**: say what you couldn't find out.

   Suggest a waiver only for the verdicts above that name one. Low severity is never a reason to suppress.

   Add a confidence, **confirmed** (you read the whole code path) or **likely** (you inferred part of it), and your own severity: critical, high, medium, low, or none for a false positive or an already fixed finding.

   Say whether a suggested change fixes a risk or only stops the rule from matching. Teams sometimes prefer the second to filing a waiver, for example `printf` instead of an `echo` that prints nothing sensitive. That is their choice, but the comment must say it changes nothing for security.

7. **Draft one comment per child**, at most 250 words including the headings, in this format:

   ```markdown
   <!-- aquasec-triage alert_hash=<alert hash> -->
   **Triage: <verdict>** (<confidence>). Scanner severity <severity>, assessed <severity>.

   **What it flags:** <one plain sentence>

   **Evidence:** <what you read and found, with links at a commit SHA: https://github.com/<owner>/<repo>/blob/<sha>/<path>#L<line>>

   **Risk here:** <who could exploit it, with what, gaining what; or why nobody can>

   **Suggested fix:** <a short diff or steps; "none needed" for a false positive>

   **Waiver:** <`sec:false-positive` or `sec:suppression` and why, or "none">

   _Drafted by an AI agent from the code at <sha>. Check it before relying on it._
   ```

   When several children of one rule share a cause, put the full analysis on the parent and a short comment on each child that links it.

8. **Show the drafts and post only the ones the user approves**, with `gh issue comment <number> --body-file <file>`.

9. **Make a fix only when the user asks**: one rule per change, following the project's own workflow, naming the issues in the pull request. The scan closes them once the finding is gone.

## Stop and report

- **A secret that may be live:** stop and tell the user at once, without its value. It must be rotated, and removing it from the code doesn't remove it from git history. Post nothing about it until the user says.
- **A confirmed exploitable critical or high finding:** report it first, before finishing the rest.
- **`gh` can't read the issues or the repository:** say so and stop.
- **More than 10 children:** triage 10 and say how many are left.

## Report

1. A table, most severe first: issue, rule, verdict, confidence, scanner and assessed severity, suggested fix in one line, comment (drafted, posted or skipped).
2. Duplicates and earlier triage you found.
3. Recommended waivers, and the children left for the next run.
