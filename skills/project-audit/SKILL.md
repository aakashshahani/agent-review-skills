---
name: project-audit
description: Deep multi-agent audit of one software project per run, in rotation across a list of repos. Four reviewer agents cover eight concerns in pairs and read every file, a verifier tries to disprove each finding, a fixer applies the confirmed ones with tests, and it commits only when everything is green. Use when the user says /project-audit, "audit the next project", or when a scheduled run fires.
---

# Project audit

Goal: each project as close to spotless as possible. One run audits ONE project end to end (or
resumes one that a usage limit cut off), then stops. All state lives on disk, so a run survives
context resets, compaction and usage limits.

## Configuration

Read `audit.config.json` from the audit home directory (ask the user for its location the first
time and remember it). It holds:

```json
{
  "audit_home": "<folder outside every repo>",
  "projects_root": "<folder the paths below are relative to>",
  "rotation": ["repo-a", "repo-b", "repo-c"],
  "claims_sources": ["<files outside the repos whose claims about the projects must match the code, e.g. a portfolio data file>"],
  "push": true
}
```

Files in `audit_home` (never inside a repo, so audit notes never become public):
- `STATE.json`: per project `status` (pending | in_progress | done), `last_audit`, `findings_open`, `notes`.
- `<project>-<YYYY-MM-DD>.md`: the report for one run.
- `work/<project>/<n>-<lens>.md`: reviewer findings, written as they go.
- `QUESTIONS.md`: anything only the user can decide.

When every project is done, start a second pass from the top that goes deeper on everything
marked "later" last time.

## Steps

1. Read STATE.json. Take the first `in_progress` project, else the first `pending`. Mark it
   in_progress with today's date. Read its README, CI config, test command and recent git log.
2. **Four reviewers in parallel** (background agents on a mid-tier model; spend the top model
   only on fixing). Each gets the project path and two lenses, must read every file in its
   lenses (skip vendored code, build output and large data files), runs only the tests and
   linters it needs (never a live paid service), writes findings to its work file as it goes
   (ending with `STATUS: COMPLETE`), and reports per finding: file:line, the problem, a concrete
   failing input or scenario, severity (MUST / SHOULD / NICE) and a proposed fix. Findings
   only, no file dumps.
   1. **Correctness + tests**: bugs, edge cases, off-by-one, wrong units, error handling, races;
      untested modules and branches, weak assertions, flaky tests, missing regression tests.
   2. **Security/privacy + performance/reliability**: secrets or personal data in files and in
      git history (including commits the host still serves after a force-push), injection,
      unsafe deserialization, SSRF, auth, vulnerable dependencies; timeouts, retries, leaks,
      unbounded memory, blocking I/O, concurrency, resource cleanup.
   3. **Claims versus reality + code quality**: every number and claim in the README, docs and
      each file in `claims_sources`, reproduced from code, tests or result files; dead links;
      the live demo loads; dead code, duplication, naming, typing, comments that lie.
   4. **Build/CI/packaging + domain methodology**: a fresh clone builds, pins, CI green, README
      setup works; for ML and data work: leakage, evaluation validity, baselines, statistics;
      for systems: benchmark validity; for web: accessibility, mobile layout, performance.
3. **Verifier**: one more agent receives every finding and tries to DISPROVE each against the
   code (reproduce it, or show it is wrong). Keep only CONFIRMED findings. The agent that
   reported a finding never confirms it.
4. **Fixer** (the top model; one fix at a time, committing after each so a usage cutoff loses
   nothing, with progress noted in `work/<project>/fix.md`): fix every confirmed MUST and SHOULD,
   adding a test that fails before the fix where possible. NICE items go to the report as "later".
5. Run the full test suite, linters and build. Repeat until green. Never weaken a test to pass.
6. Commit in small logical commits following the repo's message conventions. If `push` is true,
   push to the existing default branch only when everything is green. Never force-push, never
   change repository visibility, never deploy, never touch secrets.
7. Write the report: what was checked per lens, confirmed findings, fixes with commit hashes,
   rejected false positives, "later" items. Update STATE.json.
8. Stop after one project. If the usage limit is close, save state first (in_progress, plus notes
   on exactly where to resume).

## Never without asking the user (write to QUESTIONS.md instead)

- Removing a project, renaming a repo, changing visibility, deploying a site.
- Changing a headline number in a README or portfolio unless the code proves the old one wrong
  (then fix it and log it prominently in the report).
- Anything that costs money, and any system setting on the user's machine.
- Anything about the user's resume, employers, titles, dates or authorship.
