"""Guided lesson steps (Qt-free). Texts are in i18n under '<key>.title/.body/.task'.

``setup``  — state the qubit is put into when the step opens (None = leave it).
``check``  — function(qubit, event) -> bool; event is the last user action
             ("gate", "slider", "measure", "sample", "reset" or None).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Optional

from .qubit import Qubit

Check = Callable[[Qubit, Optional[str]], bool]


@dataclass(frozen=True)
class Step:
    key: str
    setup: str | None = None
    check: Check | None = None


def _bloch(q: Qubit):
    return q.bloch()


MODULE1: list[Step] = [
    Step("m1.s1", "zero", lambda q, e: _bloch(q)[2] < -0.99),
    Step("m1.s2", "zero", lambda q, e: abs(_bloch(q)[2]) < 0.02),
    Step("m1.s3", "zero", lambda q, e: _bloch(q)[0] > 0.99),
    Step("m1.s4", None, lambda q, e: e == "measure"),
    Step("m1.s5", None, lambda q, e: e == "sample" and abs(_bloch(q)[2]) < 0.05),
    Step("m1.s6", "plus", lambda q, e: _bloch(q)[0] < -0.99),
    Step("m1.s7", "zero", lambda q, e: abs(q.probabilities()[1] - 0.75) < 0.006),
    Step("m1.s8", None, None),
]


def setup_state(name: str) -> Qubit:
    if name == "zero":
        return Qubit.zero()
    if name == "one":
        return Qubit.one()
    if name == "plus":
        return Qubit(1, 1)
    raise ValueError(name)
