from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LevelState:
    level: int
    total_xp: int
    xp_in_level: int
    xp_needed: int
    progress_percent: int


def xp_needed_for_level(level: int) -> int:
    """XP required to move from ``level`` to the next one."""
    safe_level = max(1, int(level))
    return 100 + (safe_level - 1) * 50


def calculate_level(total_xp: int) -> LevelState:
    """Convert total accumulated XP into level-bar information."""
    remaining = max(0, int(total_xp))
    level = 1

    while remaining >= xp_needed_for_level(level):
        remaining -= xp_needed_for_level(level)
        level += 1

    needed = xp_needed_for_level(level)
    percent = int((remaining / needed) * 100) if needed else 0
    return LevelState(
        level=level,
        total_xp=max(0, int(total_xp)),
        xp_in_level=remaining,
        xp_needed=needed,
        progress_percent=min(100, max(0, percent)),
    )
