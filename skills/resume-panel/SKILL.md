---
name: resume-panel
description: Build or tailor a resume through a panel of reviewer agents that must all approve before it ships, with a fact checker that can veto. Use when the user pastes a job description, asks to tailor or rebuild their resume, or asks for a resume review. Runs a brief, a draft, parallel review, consensus rounds, compile, a parse check and a fact check.
---

# Resume panel

## What the user provides (ask once, then remember where it lives)

- **Content library**: one file listing every bullet the user has written and fact-checked,
  grouped by role and project. It is the only source of facts. Every number on a resume must be
  in it.
- **Template**: the resume layout (LaTeX or another source that compiles to PDF) and the
  command that compiles it.
- **Standing rules**: the user's fixed decisions, for example which dates and titles are exact,
  wording that failed a fact check before, whether to show a GPA, which projects lead for which
  roles. Keep them in the content library file so every reviewer sees the same rules.

## The panel (agents in `~/.claude/agents`)

| Agent | Reads as | Power |
|---|---|---|
| resume-recruiter | 10-second screener: keywords up top, jargon, red flags | vote |
| resume-ai-engineer | senior AI engineer: depth, credibility, interview risk | vote |
| resume-fde-manager | forward deployed / applied AI manager: shipping, integrations, ownership | vote |
| resume-swe-manager | new-grad software engineering manager: APIs, testing, fundamentals, layout | vote |
| resume-ats-auditor | the parser: PDF text layer and keyword coverage against the job description | vote |
| resume-honesty-auditor | fact checker against the content library and the project repos | veto on facts |

Always include the recruiter, the ATS auditor and the honesty auditor; add the one or two role
personas that fit the job. Give every reviewer the content library path in its brief.

## Process

1. **Brief.** From the job description (or the role family the user names), write five lines:
   top requirements, focus, keywords, level, what success looks like.
2. **Draft.** Select bullets from the content library only. Rewording and merging are allowed;
   new facts are not. Fill the template and compile. It must be one page.
3. **Review round.** Launch the voters in parallel, each with the PDF path, the extracted text
   (`pdftotext -layout`) and the job description. Each returns `VERDICT: APPROVE` or `CHANGES`
   with numbered required changes.
4. **Resolve.** Apply every required change that does not conflict. When reviewers conflict,
   decide in this order: honesty auditor > one page > the job's stated requirements > keyword
   coverage > persona preference. Write down each decision and the losing side's reason.
5. **Consensus round.** Send the revised PDF and the decision log back to the same reviewers
   (continue their sessions so they keep context). Repeat until every voter approves, at most
   three rounds. If one still objects after round three, show the user the disagreement and let
   them decide.
6. **Ship.** Save the PDF, and give the user the file, three talking points, one or two likely
   concerns, and the final vote tally.

## Rules

- Nothing reaches the resume that is not in the content library. New accomplishments go into the
  library first, then onto resumes.
- The honesty auditor's veto is final on facts; no vote overrides it.
- Never edit the content library or the standing rules without the user.
