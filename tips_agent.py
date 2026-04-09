"""Rule-based assistant for college saving and investing tips."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class TipsContext:
    monthly_savings: float
    monthly_expenses: float
    monthly_income: float
    current_savings: float
    goal: float


def _goal_time_phrase(context: TipsContext) -> str:
    if context.monthly_savings <= 0 or context.goal <= context.current_savings:
        return ""
    months = (context.goal - context.current_savings) / context.monthly_savings
    return f"At your current pace, you can reach your goal in about {max(months, 0):.1f} months."


def generate_tips(context: TipsContext) -> List[str]:
    tips: List[str] = []

    tips.append(
        "Use the 24-hour rule for non-essential purchases: wait a day before buying to reduce impulse spending."
    )

    if context.monthly_savings <= 0:
        tips.append(
            "Your current budget is tight. Start by cutting one recurring expense (subscriptions, delivery fees, or ride shares) this week."
        )
    else:
        savings_rate = (context.monthly_savings / context.monthly_income) * 100 if context.monthly_income > 0 else 0
        tips.append(
            f"Your estimated savings rate is {savings_rate:.1f}%. Aim for 15%+ when possible during school."
        )

    if context.current_savings < 500:
        tips.append("Build a mini emergency fund of $500 first so unexpected costs do not become credit card debt.")
    else:
        tips.append("After your emergency fund is stable, consider low-cost index funds for long-term growth.")

    if context.monthly_expenses > context.monthly_income * 0.7:
        tips.append("Housing and food likely dominate your budget. Consider roommate, meal prep, and textbook resale strategies.")

    if context.goal > 0 and context.current_savings < context.goal:
        tips.append("Automate transfers to savings right after each paycheck to make progress consistent.")

    timeline = _goal_time_phrase(context)
    if timeline:
        tips.append(timeline)

    return tips


def agent_reply(user_message: str, context: TipsContext) -> str:
    """Respond to a student's finance question with practical guidance."""
    message = user_message.strip().lower()
    if not message:
        return "Ask me something like: how to save on food, start investing, or improve your budget."

    savings = context.monthly_savings
    income = context.monthly_income
    expenses = context.monthly_expenses

    if any(word in message for word in ["food", "groceries", "meal", "eat"]):
        return (
            "Campus food tip: pick 2-3 low-cost meals you can rotate each week, "
            "buy groceries once weekly, and limit delivery to one planned day."
        )

    if any(word in message for word in ["invest", "index", "stocks", "etf", "roth"]):
        return (
            "Student investing tip: build an emergency buffer first, then consider a Roth IRA "
            "and low-cost broad-market index funds for long-term investing."
        )

    if any(word in message for word in ["debt", "credit", "card", "loan"]):
        return (
            "Debt strategy: pay at least the minimum on all balances, then direct extra money "
            "to the highest-interest debt first to reduce total interest."
        )

    if any(word in message for word in ["budget", "save", "saving", "goal"]):
        if savings <= 0:
            return (
                "Right now your budget is negative. Start by cutting one recurring expense this week "
                "and direct that amount to savings right after each paycheck."
            )
        savings_rate = (savings / income) * 100 if income > 0 else 0
        return (
            f"You are saving about ${savings:,.2f}/month ({savings_rate:.1f}% savings rate). "
            f"{_goal_time_phrase(context)}"
        ).strip()

    if expenses > income:
        return (
            "Your expenses are above your income. Focus first on reducing fixed costs "
            "(housing, subscriptions, transportation), then revisit discretionary spending."
        )

    return (
        "Strong question. A simple weekly system works best in college: track spending once per week, "
        "automate savings on payday, and keep one realistic monthly savings target."
    )
