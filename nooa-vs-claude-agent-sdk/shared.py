"""What both versions share: the domain types, the sample data and the printing.

Kept out of the two agent files so they contain only agent code.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel

Category = Literal["rent", "groceries", "transport", "software", "dining", "other"]


class Expense(BaseModel):
    description: str
    amount: float


class BudgetReview(BaseModel):
    """The final report. Built by plain Python in both versions: the numbers
    are computed, never written by the LLM. Only `advice` comes from the LLM."""

    total_spent: float
    over_budget: list[Category]
    biggest_category: Category
    advice: str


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

BUDGETS: dict[str, float] = {
    "rent": 1000.0,
    "groceries": 200.0,
    "transport": 60.0,
    "software": 25.0,
    "dining": 80.0,
}


def print_categorized(expense: Expense, category: str, rationale: str) -> None:
    print(f"  {expense.description:<28} {expense.amount:>8.2f}  -> {category}  ({rationale})")


def print_review(review: BudgetReview) -> None:
    print("\nBudget review:")
    print(f"  Total spent:  {review.total_spent:.2f}")
    print(f"  Over budget:  {', '.join(review.over_budget) or 'none'}")
    print(f"  Biggest:      {review.biggest_category}")
    print(f"  Advice:       {review.advice}")
