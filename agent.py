"""My first NOOA agent: reviews a month of expenses against a budget.

Run it:   uv run python agent.py

It shows the four building blocks of NOOA in one class:

  1. Plain Python methods       -> tools the LLM can call
  2. A PredictStrategy method   -> one LLM call, structured output
  3. A CodeAct method (default) -> the LLM writes and runs Python to solve it
  4. An orchestrator            -> plain Python that calls 2 and 3 in order
"""

from __future__ import annotations

import os

# nooa officially supports Linux/macOS/WSL 2. On native Windows, `import nooa`
# stops unless this is set. What this project uses (PredictStrategy and
# in-process CodeAct) is tested on native Windows. Must run BEFORE importing nooa.
os.environ.setdefault("NOOA_SKIP_PLATFORM_CHECK", "1")

import asyncio  # noqa: E402
from typing import Literal  # noqa: E402

from pydantic import BaseModel, Field  # noqa: E402

from nooa import Agent, PredictStrategy, hidden, strategy  # noqa: E402

# Everything at module level is visible to the code the LLM writes, unless
# hidden. The LLM client is plumbing, so keep it out of the LLM's view.
with hidden:
    from llm_setup import MODEL, llm


# ---------------------------------------------------------------------------
# Types. Return types are CONTRACTS: the framework validates the LLM's answer
# against them and makes the LLM retry if it doesn't fit.
# ---------------------------------------------------------------------------

Category = Literal["rent", "groceries", "transport", "software", "dining", "other"]


class Expense(BaseModel):
    description: str
    amount: float


class CategorizedExpense(BaseModel):
    category: Category
    # Note: a field or parameter can't be called "reasoning" (reserved by nooa).
    rationale: str = Field(description="One short sentence explaining the choice.")


class BudgetReview(BaseModel):
    total_spent: float
    over_budget: list[Category] = Field(description="Categories that exceeded their budget.")
    biggest_category: Category
    advice: str = Field(description="Two or three concrete, specific suggestions.")


# ---------------------------------------------------------------------------
# The agent. Its class docstring is the role/system prompt.
# ---------------------------------------------------------------------------


class ExpenseAgent(Agent, llm=llm):
    """You are a careful personal-finance assistant. You never guess numbers:
    you compute them with the helper methods available on `self`."""

    def __init__(self, expenses: list[Expense], budgets: dict[str, float], **kwargs):
        super().__init__(**kwargs)
        # `_private` attributes are hidden from the LLM. It sees the data only
        # through the public helper methods below, which keeps its view small
        # and controlled.
        self._expenses = expenses
        self._budgets = budgets
        self._categories: dict[int, Category] = {}

    # --- 1. Plain Python: deterministic helpers -----------------------------
    # No `...` in the body, so these just run. Because they're public, they
    # show up in the LLM's API docs (doc(self)) and it can call them.

    def list_expenses(self) -> list[dict]:
        """All expenses with their assigned category (None if not categorized yet)."""
        return [
            {"description": e.description, "amount": e.amount, "category": self._categories.get(i)}
            for i, e in enumerate(self._expenses)
        ]

    def total_by_category(self) -> dict[str, float]:
        """Sum of categorized expenses, per category."""
        totals: dict[str, float] = {}
        for i, e in enumerate(self._expenses):
            cat = self._categories.get(i, "other")
            totals[cat] = round(totals.get(cat, 0.0) + e.amount, 2)
        return totals

    def budget_for(self, category: str) -> float:
        """Monthly budget for a category (0.0 if there is none)."""
        return self._budgets.get(category, 0.0)

    # --- 2. Generation method with PredictStrategy ---------------------------
    # The body is `...`, so the LLM implements it. The docstring is the task;
    # the `expense` argument is shown to the LLM automatically (don't write
    # {expense} in the docstring). Predict = one call, no code execution:
    # right for simple classification.

    @strategy(PredictStrategy())
    async def categorize(self, expense: Expense) -> CategorizedExpense:
        """Choose the single best category for this expense."""
        ...

    # --- 3. Generation method with CodeAct (the default strategy) ------------
    # No decorator, so CodeAct: the LLM gets a Python REPL where `self` is this
    # very object. It will typically call self.total_by_category() and
    # self.budget_for(...), look at the results, then return a BudgetReview.

    async def review_budget(self) -> BudgetReview:
        """Compare this month's spending per category with the budgets and
        write a short review. Use the helper methods for every number."""
        ...

    # --- 4. Orchestrator: plain Python that sequences the LLM steps ----------
    # One method = one LLM task. The workflow itself stays deterministic,
    # so you can read, test, and debug it like normal code.

    @hidden  # The LLM doesn't need to call the whole workflow itself.
    async def review_month(self) -> BudgetReview:
        for i, expense in enumerate(self._expenses):
            result = await self.categorize(expense)
            self._categories[i] = result.category
            print(f"  {expense.description:<28} {expense.amount:>8.2f}  -> {result.category}"
                  f"  ({result.rationale})")
        return await self.review_budget()


# ---------------------------------------------------------------------------
# Example data and entry point
# ---------------------------------------------------------------------------

with hidden:
    SAMPLE_EXPENSES = [
        Expense(description="Apartment rent December", amount=950.00),
        Expense(description="REWE weekly shop", amount=84.30),
        Expense(description="Deutsche Bahn monthly ticket", amount=49.00),
        Expense(description="GitHub Copilot subscription", amount=10.00),
        Expense(description="Pizza with friends", amount=38.50),
        Expense(description="Aldi groceries", amount=61.75),
        Expense(description="ChatGPT Plus", amount=20.00),
        Expense(description="Sushi dinner", amount=72.00),
        Expense(description="Taxi to airport", amount=45.00),
    ]
    BUDGETS = {
        "rent": 1000.0,
        "groceries": 200.0,
        "transport": 60.0,
        "software": 25.0,
        "dining": 80.0,
    }


@hidden
async def main() -> None:
    print(f"Using model: {MODEL}\n\nCategorizing expenses...")
    agent = ExpenseAgent(SAMPLE_EXPENSES, BUDGETS)
    try:
        review = await agent.review_month()
    finally:
        await llm.aclose()

    print("\nBudget review:")
    print(f"  Total spent:  {review.total_spent:.2f}")
    print(f"  Over budget:  {', '.join(review.over_budget) or 'none'}")
    print(f"  Biggest:      {review.biggest_category}")
    print(f"  Advice:       {review.advice}")


if __name__ == "__main__":
    asyncio.run(main())
