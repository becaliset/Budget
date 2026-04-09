"""Financial calculation utilities for the college finance game app."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


PERIOD_TO_MONTHS = {
    "Weekly": 52 / 12,
    "Biweekly": 26 / 12,
    "Monthly": 1.0,
}


@dataclass(frozen=True)
class FinanceInputs:
    income_amount: float
    income_frequency: str
    expenses_amount: float
    expenses_frequency: str
    savings_goal: float
    current_savings: float
    annual_growth_rate_pct: float


@dataclass(frozen=True)
class FinanceSummary:
    monthly_income: float
    monthly_expenses: float
    monthly_savings: float
    goal_months: float
    projected_values: List[float]


def to_monthly(amount: float, frequency: str) -> float:
    """Convert an amount from Weekly/Biweekly/Monthly to monthly."""
    multiplier = PERIOD_TO_MONTHS[frequency]
    return amount * multiplier


def projected_savings_values(
    current_savings: float,
    monthly_savings: float,
    annual_growth_rate_pct: float,
    months: int = 24,
) -> List[float]:
    """Build month-by-month projected savings values with compounding."""
    monthly_rate = (annual_growth_rate_pct / 100) / 12
    values: List[float] = [current_savings]
    total = current_savings

    for _ in range(months):
        total = (total * (1 + monthly_rate)) + monthly_savings
        values.append(total)
    return values


def build_finance_summary(inputs: FinanceInputs, projection_months: int = 24) -> FinanceSummary:
    """Calculate monthly budget, savings recommendation, and projections."""
    monthly_income = to_monthly(inputs.income_amount, inputs.income_frequency)
    monthly_expenses = to_monthly(inputs.expenses_amount, inputs.expenses_frequency)
    monthly_savings = monthly_income - monthly_expenses

    if monthly_savings <= 0:
        goal_months = float("inf")
    else:
        remaining = max(inputs.savings_goal - inputs.current_savings, 0)
        goal_months = remaining / monthly_savings if remaining > 0 else 0.0

    projected_values = projected_savings_values(
        current_savings=inputs.current_savings,
        monthly_savings=monthly_savings,
        annual_growth_rate_pct=inputs.annual_growth_rate_pct,
        months=projection_months,
    )

    return FinanceSummary(
        monthly_income=monthly_income,
        monthly_expenses=monthly_expenses,
        monthly_savings=monthly_savings,
        goal_months=goal_months,
        projected_values=projected_values,
    )
