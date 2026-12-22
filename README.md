# agent-review-skills

Two Claude Code skills that run teams of reviewer agents, and the six agent definitions they use:

- **project-audit**: audits one repository per run, in rotation. Four reviewers read every file through eight lenses, a separate verifier tries to disprove each finding, and only confirmed findings get fixed, with a test, and committed once everything is green.
- **resume-panel**: builds or tailors a resume. Six reviewer personas (recruiter, AI engineer, forward deployed engineer manager, software engineering manager, ATS parser, fact checker) must all approve, and the fact checker can veto anything it cannot trace to the user's own content library.

Both follow the same rules: the agent that made something never signs it off, findings are written to disk as they happen so a run survives a usage limit, and nothing ships on a claim that cannot be traced to a file.

## What they have done

Measured on my own repositories, December 2026:

| Skill | Result |
|---|---|
| project-audit, first pass | 9 of 12 repositories audited; 125 commits pushed, CI green after each audit; one repository went from 108 to 196 tests. README numbers that the code did not support were corrected in several repositories. |
| resume-panel | Base US and Hong Kong resumes approved by every voter after consensus rounds. |

Not measured: how many real defects the audit misses, or whether panel-approved resumes get more interviews.

## Works with

| Surface | How | Status |
|---|---|---|
| Claude Code (CLI) | skills in `~/.claude/skills`, agents in `~/.claude/agents` | in use since December 2026, Windows 11 |
| Claude Code (desktop, IDE extensions) | same files | not tested |
| Codex, Cursor, Gemini CLI, Copilot | no subagent files in their format | not supported |
| Chat interfaces | no subagents or file access | not supported |

## Install

```bash
python install.py              # shows what it would copy, changes nothing
python install.py --install    # copies into ~/.claude (or --target DIR); never overwrites without --force
python install.py --uninstall  # removes only the files this repo installs; keeps any you edited
```

Then in Claude Code: `/project-audit`, or paste a job description and ask for a tailored resume.

project-audit reads `audit.config.json` from a folder outside your repos (see `examples/audit.config.json`): the rotation, where state and reports live, which outside files make claims about your projects, and whether to push. resume-panel needs a content library file (every bullet you have written and checked) and a template that compiles to PDF; it asks for both the first time.

## How it differs

Code review bots and linters check a diff or a rule set. project-audit reads the whole repository, checks the README's numbers against the code, and treats a finding as unconfirmed until a second agent fails to disprove it. Resume tools rewrite text; resume-panel checks every fact against the same library, and the fact checker's veto beats every vote. The reviewers are models, so they can still miss something: read the result before you send it.

## Limits

- Reviewers are language models: an audit finds what they notice, and a pass with no findings is not proof of no bugs.
- The verifier lowers false positives; it does not remove them, and it can reject a real finding it fails to reproduce.
- A full audit uses a large share of a usage window. The skill tiers models to spend less (mid-tier reviewers and verifier, the top model only for fixes), but it is not cheap.
- resume-panel is only as honest as the content library. If the library overstates something, the panel will approve it.

## Tests

```bash
python -m pytest -q   # frontmatter, panel/agent consistency, install/uninstall, and a scan for personal data
```

MIT licence.
