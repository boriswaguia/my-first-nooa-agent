# Terms

![Four words, no marketing](assets/four-agent-terms.png)

Each term sits inside the next, with the model at the core.

| Term | Answers the question | Unit | Examples |
|---|---|---|---|
| **Model** | How does it think? | one call | Claude Sonnet |
| **Agent harness** | How does it loop, act and stay on track? | one run | Claude Agent SDK, nooa strategies (Predict, CodeAct) |
| **AI agent** | Who does this job? | one job | the expense agent, Claude Code |
| **Agent platform** | How do we build, run and govern many agents? | many agents, many users | Agent.ai, Copilot Studio, Vertex AI Agent Builder, Bedrock AgentCore |
| **Agentic platform** | How does the business run with agents doing the work? | whole processes | Camunda agentic orchestration, ServiceNow AI Agents, Pega |

## Definitions

**AI agent.** A model that works toward a goal in a loop: it acts (calls a tool
or runs code), looks at the result, and decides what to do next. Ingredients:
model, instructions, tools, a loop, state. If it only answers, it's a chatbot.

**Agent harness.** The runtime around the model that makes the loop work:
running tools and code, managing context, permissions, retries, and validating
outputs. Same model, different harness, very different agent.
An *agent framework* (nooa, LangGraph, CrewAI) is a toolkit for writing agents;
it usually includes a harness.

**Agent platform.** Infrastructure for building, deploying, running and
governing many agents for many users: hosting, identity, tool registry (often
MCP), monitoring, evals, cost tracking, sometimes a marketplace.
Its focus is the agents.

**Agentic platform.** Agents run the organization's processes end to end, and
people step in for judgment and approvals. It adds process orchestration, human
tasks, authority limits, business integrations, and an audit trail of outcomes.
Its focus is the work.

Vendors often use the last two interchangeably. The distinction above is the
useful one.

## Analogy

- Model: a brilliant brain in a jar
- Harness: the body and nervous system that let it act
- Agent: a worker doing a job
- Agent platform: the staffing agency that hires, equips and supervises workers
- Agentic platform: the company where those workers run the operations
