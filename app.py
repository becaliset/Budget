"""Streamlit financial game app for college students."""

from __future__ import annotations

import math

import pandas as pd
import streamlit as st

from finance import FinanceInputs, build_finance_summary
from gamification import evaluate_milestones, garden_stage, goal_progress_percent
from storage import load_profile, save_profile
from tips_agent import TipsContext, agent_reply, generate_tips


def _default_values() -> dict:
    return {
        "income_amount": 600.0,
        "income_frequency": "Biweekly",
        "expenses_amount": 900.0,
        "expenses_frequency": "Monthly",
        "savings_goal": 1000.0,
        "current_savings": 100.0,
        "annual_growth_rate_pct": 4.0,
    }


def _inject_theme() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at top, #12263a 0%, #0b1622 50%, #070d15 100%);
            color: #e7f2ff;
        }
        h1, h2, h3, p, label, span, div {
            color: #e7f2ff;
        }
        .game-card {
            background: linear-gradient(135deg, rgba(79, 209, 197, 0.14), rgba(96, 165, 250, 0.12));
            border: 1px solid rgba(125, 211, 252, 0.35);
            border-radius: 16px;
            padding: 14px 16px;
            margin: 8px 0 12px 0;
            box-shadow: 0 8px 20px rgba(2, 16, 30, 0.25);
        }
        .badge {
            display: inline-block;
            margin-right: 8px;
            margin-top: 6px;
            padding: 4px 10px;
            border-radius: 999px;
            border: 1px solid rgba(167, 243, 208, 0.4);
            background: rgba(16, 185, 129, 0.15);
            color: #d1fae5;
            font-weight: 600;
            font-size: 0.85rem;
        }
        .garden-box {
            border-radius: 16px;
            border: 1px solid rgba(253, 224, 71, 0.45);
            background: linear-gradient(180deg, rgba(234, 179, 8, 0.15), rgba(34, 197, 94, 0.12));
            padding: 14px 16px;
            margin-bottom: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _garden_visual(current_savings: float) -> str:
    if current_savings < 100:
        plants = "🪹  🌱"
    elif current_savings < 500:
        plants = "🌱  🌿  🌱"
    elif current_savings < 1000:
        plants = "🌿  🪴  🌿"
    elif current_savings < 2500:
        plants = "🌸  🪴  🌸"
    elif current_savings < 5000:
        plants = "🌳  🌸  🌳"
    else:
        plants = "🌺  🌳  🌟  🌳  🌺"
    return plants


def main() -> None:
    st.set_page_config(page_title="Campus Cash Quest", page_icon="🎮", layout="wide")
    _inject_theme()
    st.title("🎮 Campus Cash Quest")
    st.caption("A game-like financial planning app for college students.")

    student_name = st.text_input("Enter your name (used for autosave):", value="Student")
    profile = load_profile(student_name) if student_name.strip() else {}
    defaults = {**_default_values(), **profile}

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("1) Financial Calculator")
        income_amount = st.number_input("Income amount", min_value=0.0, value=float(defaults["income_amount"]), step=10.0)
        income_frequency = st.selectbox("Income frequency", ["Weekly", "Biweekly", "Monthly"], index=["Weekly", "Biweekly", "Monthly"].index(defaults["income_frequency"]))
        expenses_amount = st.number_input(
            "Expenses amount", min_value=0.0, value=float(defaults["expenses_amount"]), step=10.0
        )
        expenses_frequency = st.selectbox(
            "Expenses frequency",
            ["Weekly", "Biweekly", "Monthly"],
            index=["Weekly", "Biweekly", "Monthly"].index(defaults["expenses_frequency"]),
        )
    with col2:
        st.subheader("2) Goals and Personalization")
        savings_goal = st.number_input("Savings goal ($)", min_value=0.0, value=float(defaults["savings_goal"]), step=50.0)
        current_savings = st.number_input(
            "Current savings ($)", min_value=0.0, value=float(defaults["current_savings"]), step=50.0
        )
        annual_growth_rate_pct = st.slider(
            "Estimated annual growth rate (%)",
            min_value=0.0,
            max_value=12.0,
            value=float(defaults["annual_growth_rate_pct"]),
            step=0.5,
        )

    inputs = FinanceInputs(
        income_amount=income_amount,
        income_frequency=income_frequency,
        expenses_amount=expenses_amount,
        expenses_frequency=expenses_frequency,
        savings_goal=savings_goal,
        current_savings=current_savings,
        annual_growth_rate_pct=annual_growth_rate_pct,
    )

    summary = build_finance_summary(inputs)
    progress_pct = goal_progress_percent(current_savings, savings_goal)
    milestones = evaluate_milestones(current_savings)
    xp_points = int(current_savings // 25)
    level = max(1, xp_points // 20 + 1)

    st.subheader("3) Recommendations")
    st.markdown('<div class="game-card">', unsafe_allow_html=True)
    st.write(f"You have saved **${summary.monthly_savings:,.2f}/month** based on your current budget.")
    st.write(f"Monthly income: **${summary.monthly_income:,.2f}** | Monthly expenses: **${summary.monthly_expenses:,.2f}**")

    if math.isinf(summary.goal_months):
        st.error("At your current budget, your savings are not positive. Reduce expenses or increase income to reach your goal.")
    else:
        st.success(f"You will hit your goal in about **{math.ceil(summary.goal_months)} months**.")
    st.markdown("</div>", unsafe_allow_html=True)

    st.subheader("4) Progress and Gamification")
    st.progress(min(progress_pct / 100, 1.0), text=f"Goal progress: {progress_pct:.1f}%")
    st.markdown(
        f"""
        <div class="garden-box">
            <div style="font-size:1.2rem; font-weight:700; margin-bottom:4px;">Garden Quest</div>
            <div style="font-size:1.05rem; margin-bottom:6px;">{_garden_visual(current_savings)}</div>
            <div><strong>Garden status:</strong> {garden_stage(current_savings)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write(f"Player level: **{level}** | XP: **{xp_points}**")
    st.markdown(
        f'<span class="badge">Progress: {progress_pct:.1f}%</span>'
        f'<span class="badge">Level {level}</span>'
        f'<span class="badge">XP {xp_points}</span>',
        unsafe_allow_html=True,
    )

    reached_text = ", ".join([f"${m}" for m in milestones.reached]) if milestones.reached else "None yet"
    st.write(f"Milestones reached: {reached_text}")
    if milestones.next_milestone is not None:
        remaining = max(milestones.next_milestone - current_savings, 0)
        st.write(f"Next milestone: **${milestones.next_milestone}** (only ${remaining:,.2f} to go)")
    else:
        st.write("You reached all listed milestones. Amazing work! 🏆")

    st.subheader("Savings Growth Over Time")
    months = list(range(0, len(summary.projected_values)))
    growth_df = pd.DataFrame({"Month": months, "Projected Savings": summary.projected_values})
    st.line_chart(growth_df, x="Month", y="Projected Savings")

    st.subheader("🎓 Student Finance Tips Agent")
    tips = generate_tips(
        TipsContext(
            monthly_savings=summary.monthly_savings,
            monthly_expenses=summary.monthly_expenses,
            monthly_income=summary.monthly_income,
            current_savings=current_savings,
            goal=savings_goal,
        )
    )
    for tip in tips:
        st.info(tip)
    user_question = st.text_input("Ask the tips agent a question:")
    if user_question.strip():
        st.success(
            agent_reply(
                user_question,
                TipsContext(
                    monthly_savings=summary.monthly_savings,
                    monthly_expenses=summary.monthly_expenses,
                    monthly_income=summary.monthly_income,
                    current_savings=current_savings,
                    goal=savings_goal,
                ),
            )
        )

    payload = {
        "income_amount": income_amount,
        "income_frequency": income_frequency,
        "expenses_amount": expenses_amount,
        "expenses_frequency": expenses_frequency,
        "savings_goal": savings_goal,
        "current_savings": current_savings,
        "annual_growth_rate_pct": annual_growth_rate_pct,
    }
    if student_name.strip():
        save_profile(student_name, payload)
        st.caption(f"Autosaved profile for {student_name.strip()}.")


if __name__ == "__main__":
    main()
