"""n-qubit state-vector simulator (Qt-free), small enough to read.

Qubit 0 is the LEFT-most symbol of a basis label: |q0 q1 … q(n-1)⟩.
The state vector index of |b0 b1 … ⟩ is b0·2^(n-1) + b1·2^(n-2) + … .
"""
from __future__ import annotations

import math

import numpy as np

from .qubit import GATES, rotation_gate

_S2 = 1 / math.sqrt(2)

ONE_QUBIT = {name: g.matrix for name, g in GATES.items()}
ONE_QUBIT["SDG"] = np.array([[1, 0], [0, -1j]], dtype=complex)
ONE_QUBIT["TDG"] = np.array([[1, 0], [0, np.exp(-1j * math.pi / 4)]], dtype=complex)
ONE_QUBIT["I"] = np.eye(2, dtype=complex)


def gate_matrix(name: str, angle: float | None = None) -> np.ndarray:
    key = name.upper()
    if key in ("RX", "RY", "RZ"):
        return rotation_gate(key, angle or 0.0).matrix
    return ONE_QUBIT[key]


class Register:
    def __init__(self, n: int) -> None:
        if not 1 <= n <= 10:
            raise ValueError("1 to 10 qubits")
        self.n = n
        self.state = np.zeros(2 ** n, dtype=complex)
        self.state[0] = 1

    # ---- helpers ------------------------------------------------------
    def copy(self) -> "Register":
        r = Register(self.n)
        r.state = self.state.copy()
        return r

    def labels(self) -> list[str]:
        return [format(i, f"0{self.n}b") for i in range(2 ** self.n)]

    def _bit(self, index: int, q: int) -> int:
        return (index >> (self.n - 1 - q)) & 1

    def _tensor(self) -> np.ndarray:
        return self.state.reshape([2] * self.n)

    # ---- gates --------------------------------------------------------
    def apply(self, name: str, target: int, angle: float | None = None) -> "Register":
        u = gate_matrix(name, angle)
        psi = np.moveaxis(self._tensor(), target, 0)
        psi = np.tensordot(u, psi, axes=([1], [0]))
        self.state = np.moveaxis(psi, 0, target).reshape(-1)
        return self

    def controlled(self, name: str, control: int, target: int,
                   angle: float | None = None) -> "Register":
        if control == target:
            raise ValueError("control and target must differ")
        u = gate_matrix(name, angle)
        new = self.state.copy()
        for i in range(2 ** self.n):
            if self._bit(i, control) == 1 and self._bit(i, target) == 0:
                j = i | (1 << (self.n - 1 - target))
                a, b = self.state[i], self.state[j]
                new[i] = u[0, 0] * a + u[0, 1] * b
                new[j] = u[1, 0] * a + u[1, 1] * b
        self.state = new
        return self

    def cnot(self, control: int, target: int) -> "Register":
        return self.controlled("X", control, target)

    def cz(self, control: int, target: int) -> "Register":
        return self.controlled("Z", control, target)

    def swap(self, a: int, b: int) -> "Register":
        return self.cnot(a, b).cnot(b, a).cnot(a, b)

    def phase_flip(self, index: int) -> "Register":
        """Oracle: multiply one basis state by −1 (used by Grover)."""
        self.state[index] *= -1
        return self

    def diffusion(self) -> "Register":
        """Grover's inversion about the mean: 2|s⟩⟨s| − I."""
        mean = self.state.mean()
        self.state = 2 * mean - self.state
        return self

    # ---- reading ------------------------------------------------------
    def probabilities(self) -> np.ndarray:
        p = np.abs(self.state) ** 2
        return p / p.sum()

    def qubit_probability_one(self, q: int) -> float:
        p = self.probabilities()
        return float(sum(p[i] for i in range(len(p)) if self._bit(i, q)))

    def reduced_bloch(self, q: int) -> tuple[float, float, float]:
        """Bloch vector of qubit ``q`` alone (partial trace); shorter than 1 when entangled."""
        psi = np.moveaxis(self._tensor(), q, 0).reshape(2, -1)
        rho = psi @ psi.conj().T
        x = 2 * rho[0, 1].real
        y = 2 * rho[1, 0].imag
        z = (rho[0, 0] - rho[1, 1]).real
        return float(x), float(y), float(z)

    def purity_of(self, q: int) -> float:
        x, y, z = self.reduced_bloch(q)
        return (1 + x * x + y * y + z * z) / 2

    def measure_all(self, rng: np.random.Generator | None = None) -> str:
        rng = rng or np.random.default_rng()
        i = int(rng.choice(len(self.state), p=self.probabilities()))
        self.state = np.zeros_like(self.state)
        self.state[i] = 1
        return format(i, f"0{self.n}b")

    def measure(self, q: int, rng: np.random.Generator | None = None) -> int:
        rng = rng or np.random.default_rng()
        p1 = self.qubit_probability_one(q)
        r = 1 if rng.random() < p1 else 0
        keep = np.array([self._bit(i, q) == r for i in range(len(self.state))])
        self.state = np.where(keep, self.state, 0)
        self.state = self.state / np.linalg.norm(self.state)
        return r

    def sample(self, shots: int, rng: np.random.Generator | None = None) -> dict[str, int]:
        rng = rng or np.random.default_rng()
        counts = rng.multinomial(shots, self.probabilities())
        return {lab: int(c) for lab, c in zip(self.labels(), counts)}

    def ket(self, digits: int = 3, eps: float = 1e-9) -> str:
        parts = []
        for lab, a in zip(self.labels(), self.state):
            if abs(a) > eps:
                re_, im_ = (0.0 if abs(a.real) < eps else a.real), (0.0 if abs(a.imag) < eps else a.imag)
                if im_ == 0:
                    coef = f"{re_:.{digits}f}"
                elif re_ == 0:
                    coef = f"{im_:.{digits}f}i"
                else:
                    coef = f"({re_:.{digits}f}{'+' if im_ >= 0 else '−'}{abs(im_):.{digits}f}i)"
                parts.append(f"{coef}|{lab}⟩")
        return " + ".join(parts).replace("+ -", "− ")


# --------------------------------------------------------------------------- noise
def decohere(bloch: tuple[float, float, float], t: float, t1: float, t2: float
             ) -> tuple[float, float, float]:
    """Bloch vector after time ``t`` with relaxation T1 (towards |0⟩) and dephasing T2.

    x, y decay as e^(−t/T2); z relaxes as 1 − (1 − z)·e^(−t/T1).  (Physical: T2 ≤ 2·T1.)
    """
    x, y, z = bloch
    d2 = math.exp(-t / t2) if t2 > 0 else 0.0
    d1 = math.exp(-t / t1) if t1 > 0 else 0.0
    return x * d2, y * d2, 1 - (1 - z) * d1


# --------------------------------------------------------------------------- algorithms
DEUTSCH_ORACLES = {"const0": (0, 0), "const1": (1, 1), "id": (0, 1), "not": (1, 0)}


def deutsch(oracle: str) -> list[tuple[str, Register]]:
    """Steps of Deutsch's algorithm for f given as (f(0), f(1)); returns snapshots."""
    f0, f1 = DEUTSCH_ORACLES[oracle]
    r = Register(2)
    steps = [("start", r.copy())]
    r.apply("X", 1)
    steps.append(("x1", r.copy()))
    r.apply("H", 0).apply("H", 1)
    steps.append(("h", r.copy()))
    new = r.state.copy()            # U_f |x, y⟩ = |x, y ⊕ f(x)⟩
    for x in (0, 1):
        if (f0, f1)[x]:
            i0, i1 = x * 2, x * 2 + 1
            new[i0], new[i1] = r.state[i1], r.state[i0]
    r.state = new
    steps.append(("oracle", r.copy()))
    r.apply("H", 0)
    steps.append(("h0", r.copy()))
    return steps


def grover(n: int, marked: int, iterations: int | None = None) -> list[tuple[str, Register]]:
    r = Register(n)
    for q in range(n):
        r.apply("H", q)
    steps = [("uniform", r.copy())]
    k = iterations if iterations is not None else max(1, int(round(math.pi / 4 * math.sqrt(2 ** n) - 0.5)))
    for _ in range(k):
        r.phase_flip(marked)
        steps.append(("oracle", r.copy()))
        r.diffusion()
        steps.append(("diffusion", r.copy()))
    return steps


def teleport(theta: float, phi: float, rng: np.random.Generator | None = None
             ) -> list[tuple[str, Register, tuple[int, int] | None]]:
    """Teleport cos(θ/2)|0⟩ + e^{iφ}sin(θ/2)|1⟩ from qubit 0 to qubit 2."""
    rng = rng or np.random.default_rng()
    r = Register(3)
    r.apply("RY", 0, theta).apply("RZ", 0, phi)
    out = [("prepare", r.copy(), None)]
    r.apply("H", 1).cnot(1, 2)
    out.append(("bell", r.copy(), None))
    r.cnot(0, 1).apply("H", 0)
    out.append(("rotate", r.copy(), None))
    m0, m1 = r.measure(0, rng), r.measure(1, rng)
    out.append(("measure", r.copy(), (m0, m1)))
    if m1:
        r.apply("X", 2)
    if m0:
        r.apply("Z", 2)
    out.append(("fix", r.copy(), (m0, m1)))
    return out
