// qubitz — single-qubit state-vector core for JavaScript.
// Mirrors the Python core (src/qubitz/core/qubit.py): same gates, same numbers.

const S2 = 1 / Math.sqrt(2);

// complex numbers as [re, im]
const c = (re, im = 0) => [re, im];
const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
const conj = (a) => [a[0], -a[1]];
const abs2 = (a) => a[0] * a[0] + a[1] * a[1];
const expi = (t) => [Math.cos(t), Math.sin(t)];

export const GATES = {
  X: { matrix: [[c(0), c(1)], [c(1), c(0)]], axis: [1, 0, 0], angle: Math.PI },
  Y: { matrix: [[c(0), c(0, -1)], [c(0, 1), c(0)]], axis: [0, 1, 0], angle: Math.PI },
  Z: { matrix: [[c(1), c(0)], [c(0), c(-1)]], axis: [0, 0, 1], angle: Math.PI },
  H: { matrix: [[c(S2), c(S2)], [c(S2), c(-S2)]], axis: [S2, 0, S2], angle: Math.PI },
  S: { matrix: [[c(1), c(0)], [c(0), c(0, 1)]], axis: [0, 0, 1], angle: Math.PI / 2 },
  T: { matrix: [[c(1), c(0)], [c(0), expi(Math.PI / 4)]], axis: [0, 0, 1], angle: Math.PI / 4 },
};

export class Qubit {
  constructor(alpha = c(1), beta = c(0)) {
    const a = typeof alpha === "number" ? c(alpha) : alpha;
    const b = typeof beta === "number" ? c(beta) : beta;
    const n = Math.sqrt(abs2(a) + abs2(b));
    if (n === 0) throw new Error("state vector cannot be zero");
    this.state = [[a[0] / n, a[1] / n], [b[0] / n, b[1] / n]];
  }

  static zero() { return new Qubit(1, 0); }
  static one() { return new Qubit(0, 1); }

  /** Point on the Bloch sphere: polar angle theta, azimuth phi (radians). */
  static fromAngles(theta, phi) {
    return new Qubit(c(Math.cos(theta / 2)), mul(expi(phi), c(Math.sin(theta / 2))));
  }

  copy() { return new Qubit(this.state[0], this.state[1]); }

  probabilities() {
    const p0 = abs2(this.state[0]);
    return [p0, 1 - p0];
  }

  bloch() {
    const [a, b] = this.state;
    const ab = mul(conj(a), b);
    return [2 * ab[0], 2 * ab[1], abs2(a) - abs2(b)];
  }

  angles() {
    const [x, y, z] = this.bloch();
    const theta = Math.acos(Math.max(-1, Math.min(1, z)));
    if (Math.sin(theta) < 1e-9) return [theta, 0];
    let phi = Math.atan2(y, x);
    if (phi < 0) phi += 2 * Math.PI;
    return [theta, phi];
  }

  apply(gate) {
    const g = typeof gate === "string" ? getGate(gate) : gate;
    const [a, b] = this.state;
    const m = g.matrix;
    const na = add(mul(m[0][0], a), mul(m[0][1], b));
    const nb = add(mul(m[1][0], a), mul(m[1][1], b));
    const n = Math.sqrt(abs2(na) + abs2(nb));
    this.state = [[na[0] / n, na[1] / n], [nb[0] / n, nb[1] / n]];
    return this;
  }

  /** Measure in the |0>,|1> basis; collapses the state. */
  measure(random = Math.random) {
    const r = random() < this.probabilities()[0] ? 0 : 1;
    this.state = r === 0 ? [c(1), c(0)] : [c(0), c(1)];
    return r;
  }

  /** Measure `shots` fresh copies; the state itself is untouched. */
  sample(shots, random = Math.random) {
    const p0 = this.probabilities()[0];
    let zeros = 0;
    for (let i = 0; i < shots; i++) if (random() < p0) zeros++;
    return [zeros, shots - zeros];
  }
}

export function getGate(name) {
  const g = GATES[String(name).trim().toUpperCase()];
  if (!g) throw new Error(`unknown gate: ${name}`);
  return g;
}

/** Rodrigues rotation of a Bloch vector — used to animate gates. */
export function rotateVector(v, axis, angle) {
  const n = Math.hypot(...axis) || 1;
  const [kx, ky, kz] = axis.map((x) => x / n);
  const [vx, vy, vz] = v;
  const co = Math.cos(angle), si = Math.sin(angle);
  const dot = kx * vx + ky * vy + kz * vz;
  const cx = ky * vz - kz * vy, cy = kz * vx - kx * vz, cz = kx * vy - ky * vx;
  return [
    vx * co + cx * si + kx * dot * (1 - co),
    vy * co + cy * si + ky * dot * (1 - co),
    vz * co + cz * si + kz * dot * (1 - co),
  ];
}
