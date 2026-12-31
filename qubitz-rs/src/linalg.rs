//! Small dense complex matrices and a Hermitian eigenvalue solver (no dependencies).

use crate::C;

#[derive(Clone, Debug)]
pub struct Mat {
    pub n: usize,
    pub d: Vec<C>,
}

impl Mat {
    pub fn zeros(n: usize) -> Self {
        Mat { n, d: vec![C::new(0.0, 0.0); n * n] }
    }
    #[inline]
    pub fn get(&self, r: usize, c: usize) -> C {
        self.d[r * self.n + c]
    }
    #[inline]
    pub fn set(&mut self, r: usize, c: usize, v: C) {
        self.d[r * self.n + c] = v;
    }
    pub fn trace(&self) -> C {
        (0..self.n).fold(C::new(0.0, 0.0), |s, i| s.add(self.get(i, i)))
    }
}

/// Eigenvalues of a Hermitian matrix, ascending.
///
/// H = A + iB is embedded as the real symmetric [[A, −B], [B, A]], whose spectrum is the
/// spectrum of H with every value twice; cyclic Jacobi rotations diagonalise it.
pub fn hermitian_eigenvalues(h: &Mat) -> Vec<f64> {
    let n = h.n;
    let m = 2 * n;
    let mut a = vec![0.0; m * m];
    for r in 0..n {
        for c in 0..n {
            let v = h.get(r, c);
            a[r * m + c] = v.re;
            a[(r + n) * m + c + n] = v.re;
            a[r * m + c + n] = -v.im;
            a[(r + n) * m + c] = v.im;
        }
    }
    for _sweep in 0..100 {
        let off: f64 = (0..m).flat_map(|i| (0..m).filter(move |&j| j != i).map(move |j| (i, j)))
            .map(|(i, j)| a[i * m + j] * a[i * m + j])
            .sum();
        if off < 1e-22 {
            break;
        }
        for p in 0..m {
            for q in p + 1..m {
                let apq = a[p * m + q];
                if apq.abs() < 1e-300 {
                    continue;
                }
                let theta = (a[q * m + q] - a[p * m + p]) / (2.0 * apq);
                let t = theta.signum() / (theta.abs() + (theta * theta + 1.0).sqrt());
                let t = if theta == 0.0 { 1.0 } else { t };
                let c = 1.0 / (t * t + 1.0).sqrt();
                let s = t * c;
                for k in 0..m {
                    let akp = a[k * m + p];
                    let akq = a[k * m + q];
                    a[k * m + p] = c * akp - s * akq;
                    a[k * m + q] = s * akp + c * akq;
                }
                for k in 0..m {
                    let apk = a[p * m + k];
                    let aqk = a[q * m + k];
                    a[p * m + k] = c * apk - s * aqk;
                    a[q * m + k] = s * apk + c * aqk;
                }
            }
        }
    }
    let mut ev: Vec<f64> = (0..m).map(|i| a[i * m + i]).collect();
    ev.sort_by(|x, y| x.partial_cmp(y).unwrap());
    // every eigenvalue appears twice: keep one of each pair
    ev.chunks(2).map(|p| (p[0] + p[1]) / 2.0).collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn pauli_y_eigenvalues() {
        let mut y = Mat::zeros(2);
        y.set(0, 1, C::new(0.0, -1.0));
        y.set(1, 0, C::new(0.0, 1.0));
        let ev = hermitian_eigenvalues(&y);
        assert!((ev[0] + 1.0).abs() < 1e-10 && (ev[1] - 1.0).abs() < 1e-10, "{ev:?}");
    }

    #[test]
    fn diagonal() {
        let mut d = Mat::zeros(3);
        for (i, v) in [0.2, 0.5, 0.3].iter().enumerate() {
            d.set(i, i, C::new(*v, 0.0));
        }
        let ev = hermitian_eigenvalues(&d);
        assert!((ev[0] - 0.2).abs() < 1e-12 && (ev[2] - 0.5).abs() < 1e-12);
    }
}
