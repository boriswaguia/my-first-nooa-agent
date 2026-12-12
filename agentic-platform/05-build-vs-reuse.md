# Build vs. reuse

A decision for the CTO.

## Recommendation

> Build only what differentiates us: the domain agents, the evals, and the case
> experience. Reuse everything else, and keep clean interfaces so any reused
> part can be swapped out.

On a small team, every week spent rebuilding auth, workflow engines or harnesses
is a week not spent on what customers pay for: agents that are reliably good at
their work.

## Decision by layer

| Layer | Decision | Use | Why |
|---|---|---|---|
| Model | Reuse | Claude and other APIs via a gateway | Training or hosting models isn't our business. Stay model-agnostic. |
| Harness | Reuse | nooa (structured agents) + Claude Agent SDK (coding tasks) | The loop, tools and retries are commodity. Pick one, standardize. |
| **Domain agents** | **Build** | Our code on the chosen harness | Core value: domain logic, prompts, typed contracts. |
| **Evals & datasets** | **Build** | Our gold sets + CI | The moat: hard to copy, proves quality, de-risks model changes. |
| Process engine | Reuse | Temporal or Camunda | Durable workflows and timers are hard to get right. Never build one. |
| **Case UI / task inbox** | **Build (thin)** | Our UI on the engine's task API | Where users feel the product. Camunda Tasklist first if speed matters. |
| Auth & tenancy | Reuse | Entra ID / Auth0 / Clerk + Postgres row-level security | Security-critical and solved. Build only the tenancy model. |
| Model gateway | Reuse | LiteLLM or a cloud gateway | Routing, quotas and cost tracking out of the box. |
| Sandboxing | Reuse | Containers / E2B / Modal | Isolating model-written code is a specialist job. |
| Observability | Reuse | OpenTelemetry + Langfuse (or nooa tracing) | Standard tooling that feeds the audit trail. |
| Integrations | Reuse first | MCP servers, vendor APIs | Build only domain connectors nobody offers. |
| **Authority limits / policy** | **Build (on a standard)** | Config + OPA or simple rules | Business-specific, but don't invent a policy language. |
| Billing | Reuse | Stripe | Never build billing. |

Four things to build; everything else reused.

## Ruled out: buying a whole agentic platform

Copilot Studio, Agentforce, ServiceNow, Pega and Camunda's agentic features are
valid for an enterprise already on that stack. For building a product, rule
them out:

- **Lock-in:** agents and processes live inside the vendor's model.
- **Margins:** their per-seat or per-action pricing sits on top of ours.
- **Differentiation:** competitors can buy the same platform tomorrow.

Exception: if customers are standardized on one of them, ship into it as a
distribution channel, not as the core.

## Criteria

| Criterion | Question | Leans toward |
|---|---|---|
| Differentiation | Would customers notice if this were better? | Yes → build |
| Commodity | Do 3+ mature options exist? | Yes → reuse |
| Risk | Is getting it wrong a security or compliance incident? | Yes → reuse specialists |
| Time to market | Does building delay the first paying customer? | Yes → reuse |
| Lock-in | Can we leave within a quarter? | No → put an interface in front |
| Data residency | Must data stay in the EU or on-prem? | Pick parts that can self-host |
| Team skills | Do we have the expertise to run it? | No → managed service |

## Risks

| Risk | Mitigation |
|---|---|
| nooa is version 0.0.x; APIs may change | Pin versions; keep agents behind our own interfaces; the Claude Agent SDK is a tested fallback |
| A model vendor changes pricing or behavior | Gateway + evals in CI: switch models and prove quality didn't drop |
| A managed service raises prices | Prefer open-source-based options (Temporal, LiteLLM, Langfuse) that can be self-hosted |
| Too many tools for a small team | Managed versions first; self-host only for cost or compliance |

## Phasing

Phases from the [journey](04-journey.md).

| Phase | Build | Reuse |
|---|---|---|
| 2. One agent | Agent + eval set | Model API, nooa, simple UI |
| 3. Workflow | Orchestrator, case file, inbox | Temporal/Camunda (managed), Postgres |
| 4. Agent platform | Tenancy model, cost dashboards | Auth, gateway, sandboxes, Stripe, observability |
| 5. Agentic platform | Policy config, domain connectors | Process engine features, MCP integrations |

## When to revisit

Re-open a reuse decision only when the reused part becomes a bottleneck
customers feel, a cost above ~15% of revenue, or a compliance blocker.
