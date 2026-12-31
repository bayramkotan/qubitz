//! qubitz — quantum circuit simulator: the engine of the qubitz app.
//!
//! * [`Circuit`] / [`StateVector`]: n-qubit state-vector simulation (up to 28 qubits),
//!   40 gates, mid-circuit measurement, reset, `if (c == k)`, shots with a seed.
//! * [`qasm`]: OpenQASM 2.0 (custom `gate` definitions, broadcasting) and the common part of
//!   OpenQASM 3, plus a one-line shorthand `"h 0; cx 0 1; measure"`; export to OpenQASM 2.0.
//! * analysis: expectation values of Pauli sums, reduced Bloch vectors, purity,
//!   entanglement entropy, fidelity, unitary matrix.
//! * [`Qubit`]: the single-qubit model of the desktop app (gates as Bloch-sphere rotations).
//!
//! No dependencies.
//!
//! ```
//! use qubitz::{qasm, Rng};
//! let c = qasm::parse_any("h 0; cx 0 1; measure", None).unwrap();
//! let r = c.run(1000, &mut Rng::seeded(1)).unwrap();
//! assert!(r.counts.keys().all(|k| k == "00" || k == "11"));
//! ```
//!
//! ```
//! use qubitz::Qubit;
//! let mut q = Qubit::zero();
//! q.apply("H").unwrap();
//! let (p0, p1) = q.probabilities();
//! assert!((p0 - 0.5).abs() < 1e-12 && (p1 - 0.5).abs() < 1e-12);
//! ```

pub mod circuit;
pub mod cli;
pub mod expr;
pub mod gates_n;
pub mod linalg;
pub mod qasm;
pub mod sim;

pub use circuit::{Circuit, Counts, Op};
pub use sim::StateVector;

use std::f64::consts::{FRAC_1_SQRT_2, PI};
use std::time::{SystemTime, UNIX_EPOCH};

/// Complex number.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct C {
    pub re: f64,
    pub im: f64,
}

impl C {
    pub const fn new(re: f64, im: f64) -> Self {
        C { re, im }
    }
    pub fn expi(t: f64) -> Self {
        C::new(t.cos(), t.sin())
    }
    pub fn abs2(self) -> f64 {
        self.re * self.re + self.im * self.im
    }
    pub fn conj(self) -> Self {
        C::new(self.re, -self.im)
    }
    pub fn add(self, o: C) -> Self {
        C::new(self.re + o.re, self.im + o.im)
    }
    pub fn mul(self, o: C) -> Self {
        C::new(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)
    }
    pub fn scale(self, k: f64) -> Self {
        C::new(self.re * k, self.im * k)
    }
}

/// A single-qubit gate: its matrix and its rotation on the Bloch sphere.
#[derive(Clone, Copy, Debug)]
pub struct Gate {
    pub name: &'static str,
    pub matrix: [[C; 2]; 2],
    pub axis: [f64; 3],
    pub angle: f64,
}

const O: C = C::new(0.0, 0.0);
const I1: C = C::new(1.0, 0.0);

/// The gates, in display order.
pub fn gates() -> [Gate; 6] {
    let s = FRAC_1_SQRT_2;
    [
        Gate { name: "X", matrix: [[O, I1], [I1, O]], axis: [1.0, 0.0, 0.0], angle: PI },
        Gate { name: "Y", matrix: [[O, C::new(0.0, -1.0)], [C::new(0.0, 1.0), O]], axis: [0.0, 1.0, 0.0], angle: PI },
        Gate { name: "Z", matrix: [[I1, O], [O, C::new(-1.0, 0.0)]], axis: [0.0, 0.0, 1.0], angle: PI },
        Gate { name: "H", matrix: [[C::new(s, 0.0), C::new(s, 0.0)], [C::new(s, 0.0), C::new(-s, 0.0)]], axis: [s, 0.0, s], angle: PI },
        Gate { name: "S", matrix: [[I1, O], [O, C::new(0.0, 1.0)]], axis: [0.0, 0.0, 1.0], angle: PI / 2.0 },
        Gate { name: "T", matrix: [[I1, O], [O, C::expi(PI / 4.0)]], axis: [0.0, 0.0, 1.0], angle: PI / 4.0 },
    ]
}

/// Look a gate up by name (case-insensitive).
pub fn get_gate(name: &str) -> Result<Gate, String> {
    let key = name.trim().to_uppercase();
    gates().into_iter().find(|g| g.name == key).ok_or_else(|| format!("unknown gate: {name}"))
}

/// One qubit: two normalised complex amplitudes.
#[derive(Clone, Copy, Debug)]
pub struct Qubit {
    pub state: [C; 2],
}

impl Qubit {
    pub fn new(alpha: C, beta: C) -> Self {
        let n = (alpha.abs2() + beta.abs2()).sqrt();
        assert!(n > 0.0, "state vector cannot be zero");
        Qubit { state: [alpha.scale(1.0 / n), beta.scale(1.0 / n)] }
    }
    pub fn zero() -> Self {
        Qubit::new(I1, O)
    }
    pub fn one() -> Self {
        Qubit::new(O, I1)
    }
    /// Point on the Bloch sphere: polar angle theta, azimuth phi (radians).
    pub fn from_angles(theta: f64, phi: f64) -> Self {
        Qubit::new(C::new((theta / 2.0).cos(), 0.0), C::expi(phi).scale((theta / 2.0).sin()))
    }
    pub fn probabilities(&self) -> (f64, f64) {
        let p0 = self.state[0].abs2();
        (p0, 1.0 - p0)
    }
    pub fn bloch(&self) -> [f64; 3] {
        let [a, b] = self.state;
        let ab = a.conj().mul(b);
        [2.0 * ab.re, 2.0 * ab.im, a.abs2() - b.abs2()]
    }
    /// (theta, phi) in radians; phi is 0 at the poles and kept in [0, 2pi).
    pub fn angles(&self) -> (f64, f64) {
        let [x, y, z] = self.bloch();
        let theta = z.clamp(-1.0, 1.0).acos();
        if theta.sin() < 1e-9 {
            return (theta, 0.0);
        }
        (theta, y.atan2(x).rem_euclid(2.0 * PI))
    }
    pub fn apply_gate(&mut self, g: &Gate) -> &mut Self {
        let [a, b] = self.state;
        let m = g.matrix;
        *self = Qubit::new(m[0][0].mul(a).add(m[0][1].mul(b)), m[1][0].mul(a).add(m[1][1].mul(b)));
        self
    }
    pub fn apply(&mut self, name: &str) -> Result<&mut Self, String> {
        let g = get_gate(name)?;
        Ok(self.apply_gate(&g))
    }
    /// Measure in the |0>,|1> basis; collapses the state.
    pub fn measure(&mut self, rng: &mut Rng) -> u8 {
        let r = if rng.next_f64() < self.probabilities().0 { 0 } else { 1 };
        *self = if r == 0 { Qubit::zero() } else { Qubit::one() };
        r
    }
    /// Measure `shots` fresh copies; the state itself is untouched.
    pub fn sample(&self, shots: u64, rng: &mut Rng) -> (u64, u64) {
        let p0 = self.probabilities().0;
        let zeros = (0..shots).filter(|_| rng.next_f64() < p0).count() as u64;
        (zeros, shots - zeros)
    }
}

/// Rodrigues rotation of a Bloch vector — used to animate gates.
pub fn rotate_vector(v: [f64; 3], axis: [f64; 3], angle: f64) -> [f64; 3] {
    let n = (axis[0] * axis[0] + axis[1] * axis[1] + axis[2] * axis[2]).sqrt().max(1e-300);
    let k = [axis[0] / n, axis[1] / n, axis[2] / n];
    let (c, s) = (angle.cos(), angle.sin());
    let dot = k[0] * v[0] + k[1] * v[1] + k[2] * v[2];
    let cr = [k[1] * v[2] - k[2] * v[1], k[2] * v[0] - k[0] * v[2], k[0] * v[1] - k[1] * v[0]];
    [0, 1, 2].map(|i| v[i] * c + cr[i] * s + k[i] * dot * (1.0 - c))
}

/// Small dependency-free random generator (xorshift64*).
pub struct Rng(u64);

impl Rng {
    pub fn seeded(seed: u64) -> Self {
        Rng(seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1)
    }
    pub fn from_time() -> Self {
        let t = SystemTime::now().duration_since(UNIX_EPOCH).map(|d| d.as_nanos() as u64).unwrap_or(1);
        Rng::seeded(t)
    }
    pub fn next_f64(&mut self) -> f64 {
        let mut x = self.0;
        x ^= x >> 12;
        x ^= x << 25;
        x ^= x >> 27;
        self.0 = x;
        (x.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 53) as f64
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn close(a: [f64; 3], b: [f64; 3]) -> bool {
        a.iter().zip(b.iter()).all(|(x, y)| (x - y).abs() < 1e-9)
    }

    #[test]
    fn basis_and_x() {
        assert!(close(Qubit::zero().bloch(), [0.0, 0.0, 1.0]));
        let mut q = Qubit::zero();
        q.apply("X").unwrap();
        assert!(close(q.bloch(), [0.0, 0.0, -1.0]));
    }

    #[test]
    fn hadamard() {
        let mut q = Qubit::zero();
        q.apply("h").unwrap();
        assert!(close(q.bloch(), [1.0, 0.0, 0.0]));
    }

    #[test]
    fn axis_angle_matches_matrix() {
        for g in gates() {
            for (th, ph) in [(0.3, 0.0), (1.2, 2.0), (2.5, 4.1)] {
                let q = Qubit::from_angles(th, ph);
                let anim = rotate_vector(q.bloch(), g.axis, g.angle);
                let mut m = q;
                m.apply_gate(&g);
                assert!(close(anim, m.bloch()), "{}", g.name);
            }
        }
    }

    #[test]
    fn p1_75_at_120_degrees() {
        let q = Qubit::from_angles(120f64.to_radians(), 0.0);
        assert!((q.probabilities().1 - 0.75).abs() < 1e-12);
    }

    #[test]
    fn sample_and_measure() {
        let mut rng = Rng::seeded(7);
        let mut q = Qubit::zero();
        q.apply("H").unwrap();
        let (z, o) = q.sample(10_000, &mut rng);
        assert_eq!(z + o, 10_000);
        assert!(z > 4700 && z < 5300, "{z}");
        let r = q.measure(&mut rng);
        assert_eq!(if r == 0 { q.probabilities().0 } else { q.probabilities().1 }, 1.0);
    }

    #[test]
    fn unknown_gate() {
        assert!(Qubit::zero().apply("Q").is_err());
    }
}
