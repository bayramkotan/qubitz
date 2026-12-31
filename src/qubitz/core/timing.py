"""Timing curves of the GUI animations (Qt-free, so the tests run without PySide6)."""
from __future__ import annotations

import math


def smooth(u: float) -> float:
    """Ease in-out on 0..1 (values outside are clamped)."""
    u = max(0.0, min(1.0, u))
    return 0.5 - 0.5 * math.cos(math.pi * u)


def landing_angle(result: int, half_turns: int = 8) -> float:
    """Total spin of a coin toss: an even number of half turns leaves face 0 up, odd leaves face 1."""
    return (half_turns + (1 if result else 0)) * math.pi


def face_up(angle: float) -> int:
    return 0 if math.cos(angle) >= 0 else 1


def stepped(u: float, steps: int, move: float = 0.6) -> tuple[float, int]:
    """Map linear u to a stop-and-go progress: each step moves, then holds.

    Returns (progress 0..1, index of the current step starting at 1)."""
    steps = max(1, steps)
    seg = min(u * steps, steps - 1e-9)
    i = int(seg)
    f = seg - i
    return (i + smooth(f / move)) / steps, i + 1


__all__ = ["face_up", "landing_angle", "smooth", "stepped"]
