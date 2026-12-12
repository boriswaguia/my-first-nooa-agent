"""Expense-review agent, written with nooa.

Run it:   uv run python nooa_agent.py
Compare:  claude_sdk_agent.py does exactly the same thing with the Claude Agent SDK.

In nooa an agent is a Python class:
  - a method with a real body is plain Python (and a tool the LLM can call),
  - a method whose body is `...` is done by the LLM: its docstring is the
    prompt, its arguments are shown to the LLM, its return type is the contract.
"""

from __future__ import annotations

from dotenv import load_dotenv

load_dotenv()  # before importing nooa: .env may set NOOA_SKIP_PLATFORM_CHECK on Windows

import asyncio  # noqa: E402
import os  # noqa: E402

from pydantic import BaseModel, Field  # noqa: E402

from nooa import Agent, PredictStrategy, hidden, strategy  # noqa: E402
from shared import BudgetReview, Category, Expense  # noqa: E402

# Module-level names are visible to the code the LLM writes. Hide the plumbing.
with hidden:
    from nooa.unifiedllm import get_llm_client
    from shared import BUDGETS, SAMPLE_EXPENSES, print_categorized, print_review

    MODEL = os.getenv("MODEL", "claude-sonnet-5-5")
    llm = get_llm_client(f"anthropic/{MODEL}")


# Return types are contracts: nooa validates the LLM's answer against them
# and makes the LLM try again if it doesn't fit.
class CategorizedExpense(BaseModel):
    category: Category
    rationale: str = Field(description="One short sentence explaining the choice.")


class Advice(BaseModel):
    advice: str = Field(description="Two or three concrete suggestions, naming real expenses.")


class ExpenseAgent(Agent, llm=llm):
    """You are a careful personal-finance assistant. You never guess numbers:
    you compute them with the helper methods available on `self`."""

    def __init__(self, expenses: list[Expense], budgets: dict[str, float], **kwargs):
        super().__init__(**kwargs)
        self._expenses = expenses  # `_private`: hidden from the LLM
        self._budgets = budgets
        self._categories: dict[int, Category] = {}

    # --- Plain Python. Public, so the LLM can call them too. -----------------

    def list_expenses(self) -> list[dict]:
        """All expenses with their assigned category."""
        return [
            {"description": e.description, "amount": e.amount, "category": self._categories.get(i)}
            for i, e in enumerate(self._expenses)
        ]

    def total_by_category(self) -> dict[str, float]:
        """Sum of expenses, per category."""
        totals: dict[str, float] = {}
        for i, e in enumerate(self._expenses):
            cat = self._categories.get(i, "other")
            totals[cat] = round(totals.get(cat, 0.0) + e.amount, 2)
        return totals

    def budget_for(self, category: str) -> float:
        """Monthly budget for a category (0.0 if there is none)."""
        return self._budgets.get(category, 0.0)

    # --- LLM steps: the body is `...` ----------------------------------------

    @strategy(PredictStrategy())  # one LLM call, no code execution
    async def categorize(self, expense: Expense) -> CategorizedExpense:
        """Choose the single best category for this expense."""
        ...

    # No decorator = CodeAct: the LLM writes Python where `self` is this
    # object, so it can call the helpers above and look at the results.
    async def write_advice(self, over_budget: list[Category]) -> Advice:
        """Give two or three concrete suggestions to bring these categories back
        under budget. Look at the individual expenses with the helper methods,
        so each suggestion names real items and amounts."""
        ...

    # --- The workflow: plain Python decides the order and does the math ------

    @hidden  # the LLM doesn't need to run the whole workflow itself
    async def review_month(self) -> BudgetReview:
        for i, expense in enumerate(self._expenses):
            result = await self.categorize(expense)
            self._categories[i] = result.category
            print_categorized(expense, result.category, result.rationale)

        totals = self.total_by_category()
        over = [c for c, total in totals.items() if total > self.budget_for(c)]
        advice = await self.write_advice(over)
        return BudgetReview(
            total_spent=round(sum(totals.values()), 2),
            over_budget=over,
            biggest_category=max(totals, key=totals.get),
            advice=advice.advice,
        )


@hidden
async def main() -> None:
    print(f"nooa ({MODEL})\n\nCategorizing expenses...")
    try:
        review = await ExpenseAgent(SAMPLE_EXPENSES, BUDGETS).review_month()
    finally:
        await llm.aclose()
    print_review(review)


if __name__ == "__main__":
    asyncio.run(main())
