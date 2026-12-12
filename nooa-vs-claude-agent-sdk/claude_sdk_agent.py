"""Expense-review agent, written with the Claude Agent SDK.

Run it:   uv run python claude_sdk_agent.py
Compare:  nooa_agent.py does exactly the same thing with nooa.

With the SDK, every LLM step is a query() call that you configure yourself:
which tools it may use, what prompt it gets, and what JSON schema it must return.
"""

from __future__ import annotations

import asyncio
import json
import os
from typing import Any

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from claude_agent_sdk import ClaudeAgentOptions, ResultMessage, create_sdk_mcp_server, query, tool
from shared import (
    BUDGETS,
    SAMPLE_EXPENSES,
    BudgetReview,
    Category,
    Expense,
    print_categorized,
    print_review,
)

load_dotenv()
MODEL = os.getenv("MODEL", "claude-sonnet-5-5")

SYSTEM_PROMPT = (
    "You are a careful personal-finance assistant. You never guess numbers: "
    "you compute them with the tools you are given."
)


# The shapes we want back. Here they are not enforced by the framework:
# we turn them into JSON schemas and validate the answers ourselves.
class CategorizedExpense(BaseModel):
    category: Category
    rationale: str = Field(description="One short sentence explaining the choice.")


class Advice(BaseModel):
    advice: str = Field(description="Two or three concrete suggestions, naming real expenses.")


# --- State and plain Python ---------------------------------------------------


class ExpenseBook:
    def __init__(self, expenses: list[Expense], budgets: dict[str, float]):
        self.expenses = expenses
        self.budgets = budgets
        self.categories: dict[int, Category] = {}

    def list_expenses(self) -> list[dict]:
        return [
            {"description": e.description, "amount": e.amount, "category": self.categories.get(i)}
            for i, e in enumerate(self.expenses)
        ]

    def total_by_category(self) -> dict[str, float]:
        totals: dict[str, float] = {}
        for i, e in enumerate(self.expenses):
            cat = self.categories.get(i, "other")
            totals[cat] = round(totals.get(cat, 0.0) + e.amount, 2)
        return totals

    def budget_for(self, category: str) -> float:
        return self.budgets.get(category, 0.0)


# --- Tools: the LLM can't call Python methods directly. Each one is wrapped
# --- as a tool on an in-process MCP server and returns MCP content blocks.


def as_tool_result(value: Any) -> dict[str, Any]:
    return {"content": [{"type": "text", "text": json.dumps(value)}]}


def build_tool_server(book: ExpenseBook):
    @tool("list_expenses", "All expenses with their assigned category.", {})
    async def list_expenses(args: dict[str, Any]) -> dict[str, Any]:
        return as_tool_result(book.list_expenses())

    @tool("total_by_category", "Sum of expenses, per category.", {})
    async def total_by_category(args: dict[str, Any]) -> dict[str, Any]:
        return as_tool_result(book.total_by_category())

    @tool("budget_for", "Monthly budget for a category (0.0 if there is none).", {"category": str})
    async def budget_for(args: dict[str, Any]) -> dict[str, Any]:
        return as_tool_result(book.budget_for(args["category"]))

    return create_sdk_mcp_server("expenses", tools=[list_expenses, total_by_category, budget_for])


# Claude sees the tools as mcp__<server>__<tool>; each must be allowed by name.
TOOL_NAMES = [f"mcp__expenses__{n}" for n in ("list_expenses", "total_by_category", "budget_for")]


# --- Run one query and get a validated object back. nooa does this for every
# --- `...` method; with the SDK it's ours to write.


async def ask(prompt: str, result_type: type[BaseModel], options: ClaudeAgentOptions) -> Any:
    options.output_format = {"type": "json_schema", "schema": result_type.model_json_schema()}
    final: ResultMessage | None = None
    async for message in query(prompt=prompt, options=options):  # read to the end
        if isinstance(message, ResultMessage):
            final = message
    if final is None or final.is_error or final.structured_output is None:
        detail = final and (final.errors or final.result)
        raise RuntimeError(f"Agent failed: {detail}")
    return result_type.model_validate(final.structured_output)  # no automatic retry


# --- LLM steps -----------------------------------------------------------------


async def categorize(expense: Expense) -> CategorizedExpense:
    # One shot, no tools. The data has to go into the prompt by hand.
    options = ClaudeAgentOptions(
        model=MODEL,
        system_prompt=SYSTEM_PROMPT,
        tools=[],  # turn off the built-in tools (Bash, Read, Edit, ...)
        max_turns=2,
    )
    prompt = (
        "Choose the single best category for this expense.\n\n"
        f"Expense:\n{expense.model_dump_json(indent=2)}"
    )
    return await ask(prompt, CategorizedExpense, options)


async def write_advice(book: ExpenseBook, over_budget: list[Category]) -> Advice:
    # Claude calls our tools one at a time, then answers.
    options = ClaudeAgentOptions(
        model=MODEL,
        system_prompt=SYSTEM_PROMPT,
        tools=[],
        mcp_servers={"expenses": build_tool_server(book)},
        allowed_tools=TOOL_NAMES,  # pre-approved, so no permission prompts
        max_turns=12,
    )
    prompt = (
        "Give two or three concrete suggestions to bring these categories back "
        "under budget. Look at the individual expenses with the tools, so each "
        "suggestion names real items and amounts.\n\n"
        f"Over-budget categories: {json.dumps(over_budget)}"
    )
    return await ask(prompt, Advice, options)


# --- The workflow: plain Python decides the order and does the math -------------


async def review_month(book: ExpenseBook) -> BudgetReview:
    for i, expense in enumerate(book.expenses):
        result = await categorize(expense)
        book.categories[i] = result.category
        print_categorized(expense, result.category, result.rationale)

    totals = book.total_by_category()
    over = [c for c, total in totals.items() if total > book.budget_for(c)]
    advice = await write_advice(book, over)
    return BudgetReview(
        total_spent=round(sum(totals.values()), 2),
        over_budget=over,
        biggest_category=max(totals, key=totals.get),
        advice=advice.advice,
    )


async def main() -> None:
    print(f"Claude Agent SDK ({MODEL})\n\nCategorizing expenses...")
    review = await review_month(ExpenseBook(SAMPLE_EXPENSES, BUDGETS))
    print_review(review)


if __name__ == "__main__":
    asyncio.run(main())
