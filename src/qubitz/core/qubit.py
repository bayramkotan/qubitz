"""Single-qubit state-vector model (Qt-free).

A qubit is two complex amplitudes  |psi> = alpha|0> + beta|1>  with
|alpha|^2 + |beta|^2 = 1.  Everything the GUI and the CLI show is derived
from these two numbers: probabilities, the Bloch vector, the angles.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

_S2 = 1.0 / math.sqrt(2.0)


@dataclass(frozen=True)
class Gate:
    """A single-qubit gate: its matrix plus its picture on the Bloch sphere.

    Every single-qubit gate is (up to a global phase) a rotation of the
    Bloch sphere by ``angle`` radians around the unit vector ``axis``.
    The GUI uses axis/angle to animate the gate.
    """

    name: str
    matrix: np.ndarray
    axis: tuple[float, float, float]
    angle: float


def _rot(axis: tuple[float, float, float], angle: float) -> np.ndarray:
    """Matrix of a rotation by ``angle`` around ``axis`` (exp(-i angle n.sigma/2))."""
    nx, ny, nz = axis
    c, s = math.cos(angle / 2.0), math.sin(angle / 2.0)
    return np.array(
        [[c - 1j * nz * s, (-1j * nx - ny) * s],
         [(-1j * nx + ny) * s, c + 1j * nz * s]],
        dtype=complex,
    )


GATES: dict[str, Gate] = {
    "X": Gate("X", np.array([[0, 1], [1, 0]], dtype=complex), (1.0, 0.0, 0.0), math.pi),
    "Y": Gate("Y", np.array([[0, -1j], [1j, 0]], dtype=complex), (0.0, 1.0, 0.0), math.pi),
    "Z": Gate("Z", np.array([[1, 0], [0, -1]], dtype=complex), (0.0, 0.0, 1.0), math.pi),
    "H": Gate("H", np.array([[_S2, _S2], [_S2, -_S2]], dtype=complex), (_S2, 0.0, _S2), math.pi),
    "S": Gate("S", np.array([[1, 0], [0, 1j]], dtype=complex), (0.0, 0.0, 1.0), math.pi / 2),
    "T": Gate("T", np.array([[1, 0], [0, np.exp(1j * math.pi / 4)]], dtype=complex),
              (0.0, 0.0, 1.0), math.pi / 4),
}


def rotation_gate(kind: str, angle: float) -> Gate:
    """Rx / Ry / Rz by ``angle`` radians."""
    axes = {"RX": (1.0, 0.0, 0.0), "RY": (0.0, 1.0, 0.0), "RZ": (0.0, 0.0, 1.0)}
    key = kind.upper()
    if key not in axes:
        raise ValueError(f"unknown rotation gate: {kind}")
    axis = axes[key]
    return Gate(key, _rot(axis, angle), axis, angle)


def get_gate(name: str) -> Gate:
    key = name.strip().upper()
    if key in GATES:
        return GATES[key]
    raise ValueError(f"unknown gate: {name}")


class Qubit:
    """One qubit, stored as a normalised complex 2-vector."""

    def __init__(self, alpha: complex = 1.0, beta: complex = 0.0) -> None:
        v = np.array([alpha, beta], dtype=complex)
        n = np.linalg.norm(v)
        if n == 0:
            raise ValueError("state vector cannot be zero")
        self.state = v / n

    # ---- construction -------------------------------------------------
    @classmethod
    def zero(cls) -> "Qubit":
        return cls(1, 0)

    @classmethod
    def one(cls) -> "Qubit":
        return cls(0, 1)

    @classmethod
    def from_angles(cls, theta: float, phi: float) -> "Qubit":
        """Point on the Bloch sphere: polar angle theta, azimuth phi (radians)."""
        return cls(math.cos(theta / 2.0), np.exp(1j * phi) * math.sin(theta / 2.0))

    @classmethod
    def from_bloch(cls, x: float, y: float, z: float) -> "Qubit":
        r = math.sqrt(x * x + y * y + z * z) or 1.0
        theta = math.acos(max(-1.0, min(1.0, z / r)))
        phi = math.atan2(y, x)
        return cls.from_angles(theta, phi)

    def copy(self) -> "Qubit":
        return Qubit(*self.state)

    # ---- quantities ---------------------------------------------------
    @property
    def alpha(self) -> complex:
        return complex(self.state[0])

    @property
    def beta(self) -> complex:
        return complex(self.state[1])

    def probabilities(self) -> tuple[float, float]:
        p0 = float(abs(self.state[0]) ** 2)
        return p0, 1.0 - p0

    def bloch(self) -> tuple[float, float, float]:
        a, b = self.state
        ab = np.conj(a) * b
        return float(2 * ab.real), float(2 * ab.imag), float(abs(a) ** 2 - abs(b) ** 2)

    def angles(self) -> tuple[float, float]:
        """(theta, phi) in radians; phi is 0 at the poles, kept in [0, 2pi)."""
        x, y, z = self.bloch()
        theta = math.acos(max(-1.0, min(1.0, z)))
        if math.sin(theta) < 1e-9:
            return theta, 0.0
        return theta, math.atan2(y, x) % (2 * math.pi)

    def canonical(self) -> tuple[complex, complex]:
        """Amplitudes with the global phase removed (alpha real and >= 0)."""
        a, b = self.state
        if abs(a) > 1e-12:
            ph = np.exp(-1j * np.angle(a))
            a, b = a * ph, b * ph
        else:
            ph = np.exp(-1j * np.angle(b))
            b = b * ph
        return complex(a), complex(b)

    # ---- dynamics -----------------------------------------------------
    def apply(self, gate: Gate | str) -> "Qubit":
        g = get_gate(gate) if isinstance(gate, str) else gate
        self.state = g.matrix @ self.state
        self.state = self.state / np.linalg.norm(self.state)
        return self

    def measure(self, rng: np.random.Generator | None = None) -> int:
        """Measure in the |0>,|1> basis: returns 0 or 1 and collapses the state."""
        rng = rng or np.random.default_rng()
        p0, _ = self.probabilities()
        result = 0 if rng.random() < p0 else 1
        self.state = np.array([1, 0] if result == 0 else [0, 1], dtype=complex)
        return result

    def sample(self, shots: int, rng: np.random.Generator | None = None) -> tuple[int, int]:
        """Measure ``shots`` freshly prepared copies; the state itself is untouched."""
        rng = rng or np.random.default_rng()
        p0, _ = self.probabilities()
        zeros = int(rng.binomial(shots, min(1.0, max(0.0, p0))))
        return zeros, shots - zeros

    # ---- display ------------------------------------------------------
    def ket(self, digits: int = 3) -> str:
        a, b = self.canonical()
        return f"{fmt_complex(a, digits)}|0⟩ + {fmt_complex(b, digits)}|1⟩"


def fmt_complex(z: complex, digits: int = 3) -> str:
    re = 0.0 if abs(z.real) < 10 ** -(digits + 1) else z.real
    im = 0.0 if abs(z.imag) < 10 ** -(digits + 1) else z.imag
    if im == 0.0:
        return f"{re:.{digits}f}"
    if re == 0.0:
        return f"{im:.{digits}f}i"
    sign = "+" if im >= 0 else "−"
    return f"({re:.{digits}f}{sign}{abs(im):.{digits}f}i)"


def rotate_vector(v: tuple[float, float, float], axis: tuple[float, float, float],
                  angle: float) -> tuple[float, float, float]:
    """Rodrigues rotation of a Bloch vector — used to animate gates."""
    vx, vy, vz = v
    kx, ky, kz = axis
    n = math.sqrt(kx * kx + ky * ky + kz * kz) or 1.0
    kx, ky, kz = kx / n, ky / n, kz / n
    c, s = math.cos(angle), math.sin(angle)
    dot = kx * vx + ky * vy + kz * vz
    cx, cy, cz = ky * vz - kz * vy, kz * vx - kx * vz, kx * vy - ky * vx
    return (vx * c + cx * s + kx * dot * (1 - c),
            vy * c + cy * s + ky * dot * (1 - c),
            vz * c + cz * s + kz * dot * (1 - c))


def slerp(a: tuple[float, float, float], b: tuple[float, float, float],
          t: float) -> tuple[float, float, float]:
    """Great-circle interpolation between two unit vectors."""
    dot = max(-1.0, min(1.0, sum(x * y for x, y in zip(a, b))))
    om = math.acos(dot)
    if om < 1e-6:
        return b
    if abs(om - math.pi) < 1e-6:  # antipodal: go over a perpendicular axis
        perp = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 1.0, 0.0)
        cx = a[1] * perp[2] - a[2] * perp[1]
        cy = a[2] * perp[0] - a[0] * perp[2]
        cz = a[0] * perp[1] - a[1] * perp[0]
        return rotate_vector(a, (cx, cy, cz), math.pi * t)
    so = math.sin(om)
    k1, k2 = math.sin((1 - t) * om) / so, math.sin(t * om) / so
    return tuple(k1 * x + k2 * y for x, y in zip(a, b))  # type: ignore[return-value]
