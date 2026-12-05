import math

import numpy as np
import pytest

from qubitz.core import Qubit
from qubitz.core.register import (DEUTSCH_ORACLES, Register, decohere, deutsch, grover,
                                  teleport)


def test_single_qubit_matches_qubit_class():
    for g in ("X", "Y", "Z", "H", "S", "T"):
        r = Register(1).apply("H", 0).apply(g, 0)
        q = Qubit.zero().apply("H").apply(g)
        assert np.allclose(r.reduced_bloch(0), q.bloch())


def test_qubit_order_is_left_to_right():
    r = Register(2).apply("X", 0)
    assert r.probabilities()[0b10] == pytest.approx(1)


def test_bell_state():
    r = Register(2).apply("H", 0).cnot(0, 1)
    p = r.probabilities()
    assert p[0b00] == pytest.approx(0.5) and p[0b11] == pytest.approx(0.5)
    assert np.allclose(r.reduced_bloch(0), (0, 0, 0))       # entangled: arrow vanishes
    assert r.purity_of(1) == pytest.approx(0.5)


def test_bell_shots_are_correlated():
    r = Register(2).apply("H", 0).cnot(0, 1)
    c = r.sample(2000, np.random.default_rng(3))
    assert c["01"] == 0 and c["10"] == 0 and c["00"] + c["11"] == 2000


def test_measure_one_qubit_collapses_partner():
    r = Register(2).apply("H", 0).cnot(0, 1)
    m = r.measure(0, np.random.default_rng(5))
    assert r.qubit_probability_one(1) == pytest.approx(m)


def test_swap_and_cz():
    r = Register(2).apply("X", 0).swap(0, 1)
    assert r.probabilities()[0b01] == pytest.approx(1)
    r = Register(2).apply("H", 0).apply("H", 1).cz(0, 1)
    assert r.state[3] == pytest.approx(-0.5)


@pytest.mark.parametrize("oracle", list(DEUTSCH_ORACLES))
def test_deutsch_one_query(oracle):
    last = deutsch(oracle)[-1][1]
    p_one = last.qubit_probability_one(0)
    balanced = DEUTSCH_ORACLES[oracle][0] != DEUTSCH_ORACLES[oracle][1]
    assert p_one == pytest.approx(1.0 if balanced else 0.0)


@pytest.mark.parametrize("marked", range(4))
def test_grover_two_qubits_finds_marked_in_one_step(marked):
    last = grover(2, marked)[-1][1]
    assert last.probabilities()[marked] == pytest.approx(1.0)


def test_grover_three_qubits_amplifies():
    last = grover(3, 5)[-1][1]
    assert last.probabilities()[5] > 0.9


def test_teleport_moves_the_state():
    for seed in range(8):
        steps = teleport(1.1, 2.3, np.random.default_rng(seed))
        bob = steps[-1][1].reduced_bloch(2)
        want = Qubit.from_angles(1.1, 2.3).bloch()
        assert np.allclose(bob, want, atol=1e-9)


def test_decoherence():
    x, y, z = decohere((1, 0, 0), t=10, t1=1e9, t2=10)
    assert x == pytest.approx(math.exp(-1)) and z == pytest.approx(0, abs=1e-6)
    assert decohere((0, 0, -1), t=1e6, t1=1, t2=1)[2] == pytest.approx(1)


def test_ket_text():
    assert Register(2).apply("H", 0).cnot(0, 1).ket() == "0.707|00⟩ + 0.707|11⟩"
