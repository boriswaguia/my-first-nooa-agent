# Corporate DNA

> Code as an artifact has never been enough. Corporate DNA is.

![Six principles](assets/corporate-dna-principles.png)

## The problem

AI can write code. But by default, an AI artifact carries the *model's* DNA,
not yours: its naming, its architecture habits, its tone. When the model
changes, that default changes too.

| | Changes when the model changes? |
|---|---|
| Code already committed | No. Code is text and stays as written. |
| The next code generated | Yes. Style, structure and choices shift with every model and harness update. |

So existing code is stable; the risk is that every new change is written by a
slightly different author. Over months the codebase drifts into a patchwork.

AI didn't create this problem; it exposed it. Teams always relied on standards
nobody wrote down, kept alive by people, reviews and onboarding. AI doesn't
absorb anything. It only sees what it's given in each session.

The evidence: only **14%** of organizations have clearly defined, consistently
applied standards for reviewing AI-generated code; 42% apply guidelines
inconsistently and 42% leave it to each team
([LeadDev AI Code Review Report 2026](https://leaddev.com/wp-content/uploads/2026/11/FINALL-AI-Code-Review-Report-2026.pdf),
325 respondents, sponsored by CodeRabbit).

## What corporate DNA is in software

| Layer | Examples |
|---|---|
| Domain language | What a "claim", "policy" or "matter" is; the names used everywhere |
| Architecture principles | Bounded contexts, "no shared databases", "events over calls" |
| Engineering conventions | Error handling, logging, testing style, naming |
| Design & brand | Colors, components, tone of voice in UI and documents |
| Quality bar | What "done" means: coverage, performance, security |
| Risk appetite | What needs approval, what's never allowed |
| Decision history | Why things are the way they are (ADRs) |

## The rule

> A rule that lives in a prompt is a wish. A rule enforced by a check is DNA.

Prompts (CLAUDE.md, AGENTS.md, skills, system prompts) guide the model, and
models follow them differently. Checks (types, tests, linters, fitness
functions, evals) don't care which model wrote the code.

DNA alone isn't enough either: a principle nobody can check is only intent.
The value is DNA written into the artifacts.

| DNA layer | Write it as (guides the AI) | Enforce it with (model-independent) |
|---|---|---|
| Domain language | Domain model, glossary | Types and schemas (Pydantic, OpenAPI) |
| Architecture | ADRs, context maps | Fitness functions (ArchUnit, import rules) in CI |
| Conventions | Coding guide | Linters, formatters, custom rules |
| Design & brand | Design tokens, component library | Visual regression tests; approved components only |
| Tone of voice | Style guide with good and bad examples | Evals scoring generated text |
| Quality bar | Definition of done | Tests, coverage gates, golden outputs |
| Process & risk | Process descriptions | Orchestrator code and authority limits |
| Decisions | ADRs | Reviews that link changes to decisions |

The [expense agent](../nooa-vs-claude-agent-sdk/) is a small example: "use the
helpers for every number" started as a prompt instruction; moving the math into
Python made it hold for every model. Run it twice and the advice wording
changes; the numbers never do.

## Six principles that should hold

For any coding agent or AI development studio, whatever the model:

1. **Write it down.** Domain language, architecture rules and quality bar exist
   before the first prompt.
2. **Enforce, don't ask.** Every rule that matters is a check in CI.
3. **Code computes, AI proposes.** Anything that must be exact is done by code.
4. **Separate creation from validation.** The agent that writes a change doesn't
   approve it.
5. **A human owns what ships.** Agents get least privilege; people keep
   accountability.
6. **Upgrade models like dependencies.** The evals pass first, then you switch.

## What practitioners argue for

These principles match what others are converging on:

- **Separate creation from validation:** 47% of organizations let the agent that
  wrote the code review it; experts quoted by
  [VentureBeat](https://venturebeat.com/technology/nearly-half-of-surveyed-engineers-and-leaders-say-the-ai-agents-that-write-their-code-also-review-it)
  warn against using the generating agent as the final validator.
- **Boring checks beat AI review:** practitioners running high PR volumes report
  that CI checks (duplication limits, dead-code detection, strict types,
  end-to-end tests) matter more than AI reviewers.
- **Least privilege and scoped access** for agents
  ([TechRadar](https://techradar.com/pro/why-ai-coding-agents-keep-stalling-before-production-and-the-governance-controls-that-fix-it),
  [InfoWorld](https://infoworld.com/article/4248100/how-ai-agents-are-changing-the-rules-of-software-governance.html)).
- **Govern at the infrastructure layer,** so policy isn't rewritten for each new
  agent or model ([InfoWorld](https://infoworld.com/article/4248100/how-ai-agents-are-changing-the-rules-of-software-governance.html)).
- **Treat coding-agent vendors as suppliers,** with supplier controls
  ([CIO](https://www.cio.com/article/4245820/claude-code-codex-and-cursor-have-become-part-of-your-software-supply-chain-without-approval.html)).
- **Policies as decision rules** specific enough to apply without escalation
  ([JetBrains](https://www.jetbrains.com/pages/enterprise-ai-governance-framework-engineering-teams/)).
- **Agents as fast junior engineers:** strong at execution, without judgment or
  restraint ([TechRadar](https://www.techradar.com/pro/ai-agents-can-only-be-trusted-as-junior-engineers)).

## Surviving model and ecosystem changes

1. **One source of truth in open formats:** Markdown, JSON Schema, OpenAPI,
   plain code. Never only inside a vendor's agent builder.
2. **Generate tool-specific files from it:** CLAUDE.md, AGENTS.md, Copilot
   instructions and skills are outputs, like client SDKs generated from an API spec.
3. **Checks run in CI, not in the AI tool,** so they hold whoever wrote the code.
4. **Use standards where they exist** (MCP, OpenTelemetry).

```
New model available
   → run the eval suite (the DNA, as tests)
   → compare with the current model
   → pass: switch      fail: stay, or adjust the guidance
```

## Refinements

- **Consistency isn't rigidity.** DNA should evolve, but on purpose, through a
  decision or an ADR, not by accident when a model changes. The enemy is drift,
  not change.
- **Not all DNA can become a check.** Judgment, taste and culture stay with
  people, through review and example.
- **Don't encode everything.** Encode what's high-risk or high-frequency; the
  rest stays flexible.

## The role of leaders

The model can't decide who you are. That stays the leader's job, and it matters
more with AI, not less.

| Leaders should | In practice |
|---|---|
| Define the non-negotiables | Decide the 10–20 rules that matter; don't leave it to model defaults or vendor templates |
| Own the source of truth | Treat specs, domain models, standards and evals as a product with an owner and a budget |
| Turn principles into checks | Measure how much of the DNA is enforced, not how much is documented |
| Keep humans accountable | Someone owns everything that reaches production |
| Govern model changes | Model upgrades are dependency upgrades: evals pass, then switch |
| Protect the ability to judge | Invest in people who can read, review and challenge AI output |
| Change DNA deliberately | New rules come through decisions and ADRs, never silently through a new model |
| Measure the right things | Escaped defects, rework, drift and rollbacks, not lines of code or tokens |

AI made writing code cheap. Leaders have to make sure "our way" doesn't become
cheap too.

## On "no need to learn coding anymore"

Partly true: people write far less code. But someone still has to read and judge
it, the way an architect doesn't lay bricks but must know a bad wall. The skill
moves from producing code to specifying, reviewing and verifying it: the work of
encoding DNA as checks.
