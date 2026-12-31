//! n-qubit state-vector simulator.
//!
//! Bit order: qubit 0 is the LEFTMOST character of a basis label, as in the
//! qubitz desktop app — `|q0 q1 … q(n-1)⟩`. (Qiskit prints the other way round.)

use crate::linalg::{hermitian_eigenvalues, Mat};
use crate::{Rng, C};

pub const MAX_QUBITS: usize = 28;

pub type M2 = [[C; 2]; 2];

const Z0: C = C::new(0.0, 0.0);

#[derive(Clone, Debug)]
pub struct StateVector {
    pub n: usize,
    pub amps: Vec<C>,
}

impl StateVector {
    /// |00…0⟩ on `n` qubits.
    pub fn new(n: usize) -> Result<Self, String> {
        if n == 0 {
            return Err("a circuit needs at least one qubit".into());
        }
        if n > MAX_QUBITS {
            return Err(format!("{n} qubits is more than the {MAX_QUBITS} this simulator holds in memory"));
        }
        let mut amps = vec![Z0; 1usize << n];
        amps[0] = C::new(1.0, 0.0);
        Ok(StateVector { n, amps })
    }

    #[inline]
    fn mask(&self, q: usize) -> usize {
        1usize << (self.n - 1 - q)
    }

    /// Bit of qubit `q` in basis index `i`.
    #[inline]
    pub fn bit(&self, i: usize, q: usize) -> usize {
        (i >> (self.n - 1 - q)) & 1
    }

    pub fn label(&self, i: usize) -> String {
        (0..self.n).map(|q| if self.bit(i, q) == 1 { '1' } else { '0' }).collect()
    }

    /// Apply a 2×2 matrix to `target`, only where every qubit in `controls` is 1.
    pub fn apply1(&mut self, target: usize, m: &M2, controls: &[usize]) {
        let t = self.mask(target);
        let cmask: usize = controls.iter().map(|&c| self.mask(c)).sum();
        for i in 0..self.amps.len() {
            if i & t != 0 || i & cmask != cmask {
                continue;
            }
            let j = i | t;
            let (a, b) = (self.amps[i], self.amps[j]);
            self.amps[i] = m[0][0].mul(a).add(m[0][1].mul(b));
            self.amps[j] = m[1][0].mul(a).add(m[1][1].mul(b));
        }
    }

    /// Apply a 4×4 matrix to the pair (q1, q2); row/column index = 2·bit(q1) + bit(q2).
    pub fn apply2(&mut self, q1: usize, q2: usize, m: &[[C; 4]; 4], controls: &[usize]) {
        let (m1, m2) = (self.mask(q1), self.mask(q2));
        let cmask: usize = controls.iter().map(|&c| self.mask(c)).sum();
        for i in 0..self.amps.len() {
            if i & (m1 | m2) != 0 || i & cmask != cmask {
                continue;
            }
            let idx = [i, i | m2, i | m1, i | m1 | m2];
            let v = idx.map(|k| self.amps[k]);
            for r in 0..4 {
                let mut s = Z0;
                for c in 0..4 {
                    s = s.add(m[r][c].mul(v[c]));
                }
                self.amps[idx[r]] = s;
            }
        }
    }

    pub fn swap(&mut self, a: usize, b: usize, controls: &[usize]) {
        let (ma, mb) = (self.mask(a), self.mask(b));
        let cmask: usize = controls.iter().map(|&c| self.mask(c)).sum();
        for i in 0..self.amps.len() {
            if i & ma != 0 && i & mb == 0 && i & cmask == cmask {
                self.amps.swap(i, (i & !ma) | mb);
            }
        }
    }

    pub fn probabilities(&self) -> Vec<f64> {
        self.amps.iter().map(|a| a.abs2()).collect()
    }

    pub fn norm2(&self) -> f64 {
        self.amps.iter().map(|a| a.abs2()).sum()
    }

    /// P(qubit q = 1).
    pub fn prob_one(&self, q: usize) -> f64 {
        let m = self.mask(q);
        self.amps.iter().enumerate().filter(|(i, _)| i & m != 0).map(|(_, a)| a.abs2()).sum()
    }

    /// Projective Z measurement of one qubit; the state collapses.
    pub fn measure(&mut self, q: usize, rng: &mut Rng) -> u8 {
        let p1 = self.prob_one(q);
        let r = if rng.next_f64() < p1 { 1 } else { 0 };
        self.collapse(q, r, if r == 1 { p1 } else { 1.0 - p1 });
        r
    }

    fn collapse(&mut self, q: usize, r: u8, p: f64) {
        let m = self.mask(q);
        let k = 1.0 / p.max(1e-300).sqrt();
        for (i, a) in self.amps.iter_mut().enumerate() {
            if ((i & m != 0) as u8) == r {
                *a = a.scale(k);
            } else {
                *a = Z0;
            }
        }
    }

    pub fn reset(&mut self, q: usize, rng: &mut Rng) {
        if self.measure(q, rng) == 1 {
            self.apply1(q, &[[Z0, C::new(1.0, 0.0)], [C::new(1.0, 0.0), Z0]], &[]);
        }
    }

    /// `shots` basis-state indices drawn from |amplitude|² (the state is not changed).
    pub fn sample(&self, shots: u64, rng: &mut Rng) -> Vec<usize> {
        let mut cum = Vec::with_capacity(self.amps.len());
        let mut acc = 0.0;
        for a in &self.amps {
            acc += a.abs2();
            cum.push(acc);
        }
        let total = acc;
        (0..shots)
            .map(|_| {
                let r = rng.next_f64() * total;
                cum.partition_point(|&c| c <= r).min(self.amps.len() - 1)
            })
            .collect()
    }

    /// ⟨ψ|P|ψ⟩ for a Pauli string given per qubit (`I`, `X`, `Y`, `Z`).
    pub fn expect_pauli(&self, ops: &[(usize, char)]) -> f64 {
        let mut flip = 0usize;
        let mut zmask = 0usize;
        let mut ys = 0usize;
        for &(q, p) in ops {
            let m = self.mask(q);
            match p {
                'X' => flip |= m,
                'Y' => {
                    flip |= m;
                    zmask |= m;
                    ys += 1;
                }
                'Z' => zmask |= m,
                _ => {}
            }
        }
        // P|i⟩ = phase(i) |i ^ flip⟩ with phase = i^ys · (−1)^{popcount(i & zmask)}
        // (Y = i·X·Z acting as X after Z)
        let iy = match ys % 4 {
            0 => C::new(1.0, 0.0),
            1 => C::new(0.0, 1.0),
            2 => C::new(-1.0, 0.0),
            _ => C::new(0.0, -1.0),
        };
        let mut s = Z0;
        for (i, a) in self.amps.iter().enumerate() {
            if a.abs2() == 0.0 {
                continue;
            }
            let sign = if (i & zmask).count_ones() % 2 == 1 { -1.0 } else { 1.0 };
            let j = i ^ flip;
            // ⟨ψ|P|ψ⟩ = Σ_i conj(ψ_j) · phase · ψ_i
            s = s.add(self.amps[j].conj().mul(iy).mul(*a).scale(sign));
        }
        s.re
    }

    /// Bloch vector of one qubit (from the reduced state).
    pub fn bloch(&self, q: usize) -> [f64; 3] {
        [self.expect_pauli(&[(q, 'X')]), self.expect_pauli(&[(q, 'Y')]), self.expect_pauli(&[(q, 'Z')])]
    }

    /// Reduced density matrix of the listed qubits (in that order).
    pub fn reduced(&self, keep: &[usize]) -> Mat {
        let k = keep.len();
        let d = 1usize << k;
        let mut rho = Mat::zeros(d);
        let keep_mask: usize = keep.iter().map(|&q| self.mask(q)).sum();
        let sub = |i: usize| -> usize {
            keep.iter().fold(0, |acc, &q| (acc << 1) | self.bit(i, q))
        };
        // group amplitudes by the traced-out bits
        let mut groups: std::collections::HashMap<usize, Vec<(usize, C)>> = std::collections::HashMap::new();
        for (i, a) in self.amps.iter().enumerate() {
            if a.abs2() > 0.0 {
                groups.entry(i & !keep_mask).or_default().push((sub(i), *a));
            }
        }
        for g in groups.values() {
            for &(r, ar) in g {
                for &(c, ac) in g {
                    rho.set(r, c, rho.get(r, c).add(ar.mul(ac.conj())));
                }
            }
        }
        rho
    }

    /// Von Neumann entropy (bits) of the listed qubits.
    pub fn entropy(&self, keep: &[usize]) -> Result<f64, String> {
        if keep.len() > 10 {
            return Err("entropy: at most 10 qubits in the kept part".into());
        }
        let ev = hermitian_eigenvalues(&self.reduced(keep));
        Ok(ev.iter().filter(|&&l| l > 1e-12).map(|&l| -l * l.log2()).sum::<f64>().max(0.0))
    }

    /// Tr(ρ²) of the listed qubits.
    pub fn purity(&self, keep: &[usize]) -> f64 {
        let r = self.reduced(keep);
        let d = r.n;
        let mut s = 0.0;
        for i in 0..d {
            for j in 0..d {
                s += r.get(i, j).abs2();
            }
        }
        s
    }

    /// |⟨a|b⟩|².
    pub fn fidelity(&self, other: &StateVector) -> f64 {
        let mut s = Z0;
        for (a, b) in self.amps.iter().zip(other.amps.iter()) {
            s = s.add(a.conj().mul(*b));
        }
        s.abs2()
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::gates_n::matrix1;

    #[test]
    fn bell_state() {
        let mut s = StateVector::new(2).unwrap();
        s.apply1(0, &matrix1("h", &[]).unwrap(), &[]);
        s.apply1(1, &matrix1("x", &[]).unwrap(), &[0]);
        let p = s.probabilities();
        assert!((p[0] - 0.5).abs() < 1e-12 && (p[3] - 0.5).abs() < 1e-12);
        assert!((s.expect_pauli(&[(0, 'Z'), (1, 'Z')]) - 1.0).abs() < 1e-12);
        assert!((s.expect_pauli(&[(0, 'X'), (1, 'X')]) - 1.0).abs() < 1e-12);
        assert!((s.expect_pauli(&[(0, 'Y'), (1, 'Y')]) + 1.0).abs() < 1e-12);
        assert!((s.entropy(&[0]).unwrap() - 1.0).abs() < 1e-9);
        assert!((s.purity(&[0]) - 0.5).abs() < 1e-12);
        assert!(s.bloch(0).iter().all(|v| v.abs() < 1e-12));
    }

    #[test]
    fn y_expectation_on_plus_i() {
        let mut s = StateVector::new(1).unwrap();
        s.apply1(0, &matrix1("h", &[]).unwrap(), &[]);
        s.apply1(0, &matrix1("s", &[]).unwrap(), &[]);
        let b = s.bloch(0);
        assert!((b[1] - 1.0).abs() < 1e-12, "{b:?}");
    }

    #[test]
    fn label_order_q0_left() {
        let mut s = StateVector::new(3).unwrap();
        s.apply1(0, &matrix1("x", &[]).unwrap(), &[]);
        let i = s.probabilities().iter().position(|&p| p > 0.5).unwrap();
        assert_eq!(s.label(i), "100");
    }
}
