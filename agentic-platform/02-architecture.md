# Architecture

> An agentic platform runs a company's processes. Agents do the work, systems
> do the execution, and people step in for judgment, approvals and exceptions.
> Every input enters the platform, and every output (an action in the real
> world or an artifact) leaves it with a record of who or what did it.

## Building blocks

```
┌────────────────────────────────────────────────────────────┐
│ INTERACTION: console · inbox of human tasks · chat ·       │
│ embedded in Teams/Outlook/Jira                             │
├────────────────────────────────────────────────────────────┤
│ PROCESS ENGINE: BPMN processes + adaptive cases            │
│ (state, timers, gates, escalations)                        │
├────────────────────────────────────────────────────────────┤
│ AGENTS: one per kind of work (classify, assess, write...)  │
├────────────────────────────────────────────────────────────┤
│ RULES & POLICIES: DMN, authority limits ("agent may        │
│ approve up to €5,000"), compliance rules                   │
├────────────────────────────────────────────────────────────┤
│ INTEGRATIONS: core systems, email, documents, APIs (MCP)   │
├────────────────────────────────────────────────────────────┤
│ RECORD: audit trail, artifacts, traces, metrics            │
└────────────────────────────────────────────────────────────┘
```

**Authority limits** are the key design element: they define where an agent's
autonomy ends and a person's begins, like delegation of authority in a company.

## Mapping BPMN onto agents

| BPMN element | Classic process | Agentic platform |
|---|---|---|
| User task | A person does the work | **Agent task**; a human task only for approvals or exceptions |
| Service task | API call | Same: deterministic integration, no LLM |
| Business rule task | DMN table | Same: keep rules deterministic |
| Gateway | Fixed condition | Fixed where possible, an agent decision where judgment is needed |
| Events | Trigger the process | Same, and agents can raise events ("missing document") |
| Data objects | Documents passed around | Artifacts produced by agents |

The process model stays the backbone. Agents mostly replace user tasks, not the
process itself: code decides the order, the LLM does the judgment inside a step.

## When BPMN is too rigid: CMMN

BPMN assumes the path is known in advance. Knowledge work (investigations,
complex claims, legal cases) is adaptive: the next step depends on what you
find. Case management (CMMN) fits that work, and it is where agents add the most.

| CMMN concept | Meaning | Agentic version |
|---|---|---|
| Case file | Everything known about the case | Shared state agents read and write |
| Stages | Phases that can overlap or repeat | Agents work inside the active stage |
| Discretionary tasks | Optional tasks, chosen as needed | Agents propose which ones to run |
| Sentries | "When X happens, enable Y" | Events that wake agents |
| Milestones | Goals reached | Checkpoints with human sign-off |

A good platform supports both: structured processes with agents in the tasks,
and adaptive cases where agents plan the next steps within guardrails.

## Design principles

1. **People at the gates.** Agents propose, people approve where it matters.
2. **No human-to-human handoffs.** The platform takes over coordination;
   people still talk to people for negotiation, accountability and relationships.
3. **Deterministic orchestration, probabilistic steps.** The workflow is code;
   the LLM is used inside a step.
4. **Code verifies what the LLM proposes.** Numbers, rules and limits are
   checked by code, never trusted from model output.
5. **Least privilege.** Each agent gets only the tools its role needs; model-
   written code runs in a sandbox.
6. **Meet users where they work.** A central console for oversight, agents
   embedded in existing tools for everyone else.

## Where nooa fits

- Process engine: Temporal or Camunda (long-running, timers, human tasks)
- Each agent task: a nooa agent with typed inputs and outputs
- Each gateway needing judgment: a `PredictStrategy` method returning a typed decision
- Authority limits and rules: plain Python or DMN, never the LLM
