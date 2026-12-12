# Journey: from one agent to an agentic platform

Each phase climbs one layer of the [stack](01-terms.md), ends with something
that works, and builds on the phase before. The running example is the
[DTF print shop](03-use-cases.md#dtf-print-shop); the path is the same for any domain.

```
Phase 0  Model             done
Phase 1  Harness           mostly done
Phase 2  One agent         ← next
Phase 3  Several agents + workflow
Phase 4  Agent platform
Phase 5  Agentic platform
```

## Phase 0: Model (done)

Understand what an LLM can and can't do on its own. Learned: typed outputs, and
don't let the model do the math.

## Phase 1: Harness (mostly done)

Understand the loop: tools, context, retries, validation. Done: the same agent
in nooa and the Claude Agent SDK, side by side
([code](../nooa-vs-claude-agent-sdk/)).
Remaining: tracing (`nooa start-dev`) and evals, knowing how often an agent is
right rather than that it worked once.

## Phase 2: One real agent, one real job

**Goal:** one agent that solves one painful task for one real user.

**Example:** `ArtworkAgent`. Takes a customer file, returns a typed report (DPI,
transparency, thin lines, printable yes/no) plus fixes or a question for the
customer.

**Build:** the agent (nooa), with code for everything measurable (DPI and size
are math); an eval set of 30–50 real files with known answers; a minimal UI.

**Done when:** a real shop owner uses it on real orders, and accuracy is measured
against the eval set.

## Phase 3: Several agents and a workflow

**Goal:** agents hand work to each other inside a process, with a human gate.

**Example:** order to approved job:
`IntakeAgent` → `ArtworkAgent` → `ProofAgent` → owner approves → production queue.

**Build:** orchestrator in plain Python (stages, retries, escalation); a case file
in Postgres; a human task inbox; full traces for every case.

**Done when:** an order goes from first message to approved proof with the owner
touching it only at the gate.

## Phase 4: Agent platform

**Goal:** run it for many shops, safely and affordably.

**Build:** multi-tenancy; auth and roles; isolated workers per job (CodeAct must
not run in shared processes); model gateway with cost per shop and quotas;
monitoring and evals in CI; billing.

**Done when:** 5–10 shops use it daily, with known cost per order and margin.

## Phase 5: Agentic platform

**Goal:** agents run the shop's front office end to end; people handle judgment
and exceptions.

**Build:** process engine for long-running cases with timers ("no reply in 48h →
remind"); adaptive cases where agents choose discretionary tasks; authority
limits as configuration ("may approve reprints up to €30"); integrations
(Shopify/Etsy, email, WhatsApp, the printer's RIP software, shipping); audit
trail and outcome metrics.

**Done when:** the owner mostly works from the exception inbox, and the numbers
prove it.

## What changes at each step

| Phase | Main question | The hard part |
|---|---|---|
| 2 | Does it work? | Accuracy, evals |
| 3 | Does the process work? | Handoffs, state, human gates |
| 4 | Does it work for many customers? | Security, cost, isolation |
| 5 | Does the business run on it? | Integrations, trust, authority limits |

## Two rules

1. **Don't skip Phase 2.** A platform multiplies quality and mistakes alike.
2. **Sell in Phase 3, build Phase 4 after.** Multi-tenancy and billing are worth
   building only when a second and third customer are waiting.
