# My first NOOA agent

An expense-review agent built with the NOOA framework from `../labs-OO-Agents`.
All the code is in `agent.py`, with comments explaining each part.

## Run it

```powershell
uv run python agent.py
```

By default it uses your **local Claude Code login** through `claude_code_llm.py`, so no API key is needed.
Each LLM turn runs `claude -p` with Claude Code's own tools off and a JSON schema forcing a reply NOOA understands.
Set `CLAUDE_MODEL=opus` (or `haiku`) in `.env` to change model. To use an API key instead, set
`LLM_BACKEND=api` plus one key (see `.env.example`).

## What happens

1. `review_month()` is plain Python. It loops over the expenses.
2. For each one it calls `categorize()`, a `...` method using **PredictStrategy**:
   one LLM call that must return a valid `CategorizedExpense`.
3. Then it calls `review_budget()`, a `...` method using **CodeAct** (the default).
   The LLM writes Python in a REPL where `self` is the live agent, calls
   `self.total_by_category()` / `self.budget_for()`, and returns a `BudgetReview`.

## See what the LLM sees

```powershell
$env:OPENAI_API_KEY="dummy"; uv run python -c "import agent; from nooa.agentdoc import doc; print(doc(agent.ExpenseAgent(agent.SAMPLE_EXPENSES, agent.BUDGETS)))"
```

## See every step (trace viewer)

```powershell
uv add "nooa[cli,viewer]"
uv run nooa start-dev      # then run the agent and open http://localhost:5001
```

## Things to try

- Rename `categorize` to `categorize_strictly` or change its docstring, and watch the answers change.
- Remove `@strategy(PredictStrategy())` from `categorize` so it uses CodeAct, and compare in the trace viewer.
- Make `budget_for` private (`_budget_for`). The LLM can no longer see it and has to work around that.
- Add a `"subscriptions"` category to `Category` and to `BUDGETS`.
