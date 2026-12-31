"""Timing curves of the live animations (Qt-free, no window needed)."""
import math

from qubitz.core.timing import face_up, landing_angle, stepped


def test_coin_lands_on_the_measured_face():
    for r in (0, 1):
        assert face_up(landing_angle(r)) == r
        assert face_up(landing_angle(r, half_turns=12)) == r


def test_stepped_starts_and_ends_at_the_ends():
    assert stepped(0.0, 4) == (0.0, 1)
    p, i = stepped(1.0, 4)
    assert math.isclose(p, 1.0, abs_tol=1e-6) and i == 4


def test_stepped_holds_between_steps():
    # the second half of each step is a pause: progress stays at the step boundary
    a, _ = stepped(0.20, 4)
    b, _ = stepped(0.24, 4)
    assert math.isclose(a, 0.25) and math.isclose(b, 0.25)


def test_stepped_is_monotonic():
    vals = [stepped(k / 200, 3)[0] for k in range(201)]
    assert all(x <= y + 1e-12 for x, y in zip(vals, vals[1:]))
