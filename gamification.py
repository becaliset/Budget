"""Gamification logic: milestones, progress, and garden stage."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List


MILESTONES = [100, 500, 1000, 2500, 5000, 10000]


@dataclass(frozen=True)
class MilestoneProgress:
    reached: List[int]
    next_milestone: int | None


def evaluate_milestones(current_savings: float) -> MilestoneProgress:
    reached = [m for m in MILESTONES if current_savings >= m]
    next_targets = [m for m in MILESTONES if current_savings < m]
    next_milestone = next_targets[0] if next_targets else None
    return MilestoneProgress(reached=reached, next_milestone=next_milestone)


def goal_progress_percent(current_savings: float, goal: float) -> float:
    if goal <= 0:
        return 0.0
    return min((current_savings / goal) * 100, 100.0)


def garden_stage(current_savings: float) -> str:
    """Return a simple visual stage for the savings garden."""
    if current_savings < 100:
        return "Seed planted 🌱"
    if current_savings < 500:
        return "Sprout growing 🌿"
    if current_savings < 1000:
        return "Healthy plant 🪴"
    if current_savings < 2500:
        return "Blooming flowers 🌸"
    if current_savings < 5000:
        return "Fruit-bearing tree 🌳"
    return "Prosperity garden in full bloom 🌺🌳🌟"
