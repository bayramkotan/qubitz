import math

import numpy as np
import pytest

from qubitz.core import GATES, Qubit, rotate_vector, rotation_gate, slerp
from qubitz.core.lessons import MODULE1, setup_state


def close(a, b, tol=1e-9):
    return all(abs(x - y) < tol for x, y in zip(a, b))


def test_basis_states():
    assert close(Qubit.zero().bloch(), (0, 0, 1))
    assert close(Qubit.one().bloch(), (0, 0, -1))
    assert Qubit.zero().probabilities() == (1.0, 0.0)


def test_x_flips():
    q = Qubit.zero().apply("X")
    assert close(q.bloch(), (0, 0, -1))


def test_h_makes_plus():
    q = Qubit.zero().apply("H")
    assert close(q.bloch(), (1, 0, 0))
    p0, p1 = q.probabilities()
    assert abs(p0 - 0.5) < 1e-12 and abs(p1 - 0.5) < 1e-12


def test_hh_is_identity():
    q = Qubit.from_angles(1.1, 2.3)
    before = q.bloch()
    q.apply("H").apply("H")
    assert close(q.bloch(), before)


def test_phase_gates_keep_probabilities():
    q = Qubit(1, 1)
    for g in ("Z", "S", "T"):
        q.apply(g)
        assert abs(q.probabilities()[0] - 0.5) < 1e-12


def test_s_twice_equals_z():
    a = Qubit(1, 1).apply("S").apply("S")
    b = Qubit(1, 1).apply("Z")
    assert close(a.bloch(), b.bloch())


@pytest.mark.parametrize("name", list(GATES))
def test_gate_axis_angle_matches_matrix(name):
    """The animation (axis/angle) must end where the matrix ends."""
    g = GATES[name]
    for th, ph in ((0.3, 0.0), (1.2, 2.0), (2.5, 4.1), (math.pi / 2, math.pi)):
        q = Qubit.from_angles(th, ph)
        anim_end = rotate_vector(q.bloch(), g.axis, g.angle)
        assert close(anim_end, q.copy().apply(g).bloch(), 1e-9)


def test_rotation_gates():
    q = Qubit.zero().apply(rotation_gate("RY", math.pi / 2))
    assert close(q.bloch(), (1, 0, 0))


def test_angles_roundtrip():
    q = Qubit.from_angles(math.radians(120), math.radians(45))
    th, ph = q.angles()
    assert abs(math.degrees(th) - 120) < 1e-9
    assert abs(math.degrees(ph) - 45) < 1e-9
    assert abs(q.probabilities()[1] - 0.75) < 1e-12


def test_measure_collapses():
    rng = np.random.default_rng(1)
    q = Qubit(1, 1)
    r = q.measure(rng)
    assert r in (0, 1)
    assert q.probabilities()[r] == 1.0


def test_sample_statistics_and_state_untouched():
    rng = np.random.default_rng(7)
    q = Qubit(1, 1)
    z, o = q.sample(10000, rng)
    assert z + o == 10000
    assert 4700 < z < 5300
    assert close(q.bloch(), (1, 0, 0))


def test_slerp_endpoints_and_antipodal():
    a, b = (0, 0, 1), (1, 0, 0)
    assert close(slerp(a, b, 0), a, 1e-9)
    assert close(slerp(a, b, 1), b, 1e-9)
    mid = slerp((0, 0, 1), (0, 0, -1), 0.5)
    assert abs(sum(c * c for c in mid) - 1) < 1e-9


def test_ket_text():
    assert Qubit.zero().ket() == "1.000|0⟩ + 0.000|1⟩"


def test_lesson_checks():
    s = {st.key: st for st in MODULE1}
    assert s["m1.s1"].check(Qubit.zero().apply("X"), "gate")
    assert not s["m1.s1"].check(Qubit.zero(), "gate")
    assert s["m1.s2"].check(Qubit.from_angles(math.pi / 2, 0), "slider")
    assert s["m1.s3"].check(Qubit.zero().apply("H"), "gate")
    assert s["m1.s6"].check(setup_state("plus").apply("Z"), "gate")
    assert s["m1.s6"].check(setup_state("plus").apply("S").apply("S"), "gate")
    assert s["m1.s7"].check(Qubit.from_angles(math.radians(120), 0), "slider")
