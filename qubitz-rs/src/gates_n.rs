//! The gate set of the n-qubit simulator (OpenQASM 2 `qelib1.inc` / OpenQASM 3 `stdgates.inc` names).

use crate::sim::{StateVector, M2};
use crate::C;
use std::f64::consts::{FRAC_1_SQRT_2, PI};

#[derive(Clone, Copy, Debug)]
pub struct GateInfo {
    pub name: &'static str,
    pub qubits: usize,
    pub params: usize,
    pub about: &'static str,
}

pub const GATES: &[GateInfo] = &[
    GateInfo { name: "id", qubits: 1, params: 0, about: "identity" },
    GateInfo { name: "x", qubits: 1, params: 0, about: "Pauli X, bit flip (NOT)" },
    GateInfo { name: "y", qubits: 1, params: 0, about: "Pauli Y" },
    GateInfo { name: "z", qubits: 1, params: 0, about: "Pauli Z, phase flip" },
    GateInfo { name: "h", qubits: 1, params: 0, about: "Hadamard, |0⟩ → |+⟩" },
    GateInfo { name: "s", qubits: 1, params: 0, about: "√Z, phase i" },
    GateInfo { name: "sdg", qubits: 1, params: 0, about: "S†" },
    GateInfo { name: "t", qubits: 1, params: 0, about: "√S, phase e^{iπ/4}" },
    GateInfo { name: "tdg", qubits: 1, params: 0, about: "T†" },
    GateInfo { name: "sx", qubits: 1, params: 0, about: "√X" },
    GateInfo { name: "sxdg", qubits: 1, params: 0, about: "√X†" },
    GateInfo { name: "rx", qubits: 1, params: 1, about: "rotation about X by θ" },
    GateInfo { name: "ry", qubits: 1, params: 1, about: "rotation about Y by θ" },
    GateInfo { name: "rz", qubits: 1, params: 1, about: "rotation about Z by θ" },
    GateInfo { name: "p", qubits: 1, params: 1, about: "phase λ on |1⟩ (= u1)" },
    GateInfo { name: "u1", qubits: 1, params: 1, about: "phase λ on |1⟩" },
    GateInfo { name: "u2", qubits: 1, params: 2, about: "u2(φ, λ) = u3(π/2, φ, λ)" },
    GateInfo { name: "u3", qubits: 1, params: 3, about: "general rotation u3(θ, φ, λ)" },
    GateInfo { name: "u", qubits: 1, params: 3, about: "general rotation u(θ, φ, λ)" },
    GateInfo { name: "cx", qubits: 2, params: 0, about: "controlled X (CNOT)" },
    GateInfo { name: "cy", qubits: 2, params: 0, about: "controlled Y" },
    GateInfo { name: "cz", qubits: 2, params: 0, about: "controlled Z" },
    GateInfo { name: "ch", qubits: 2, params: 0, about: "controlled H" },
    GateInfo { name: "csx", qubits: 2, params: 0, about: "controlled √X" },
    GateInfo { name: "crx", qubits: 2, params: 1, about: "controlled Rx(θ)" },
    GateInfo { name: "cry", qubits: 2, params: 1, about: "controlled Ry(θ)" },
    GateInfo { name: "crz", qubits: 2, params: 1, about: "controlled Rz(θ)" },
    GateInfo { name: "cp", qubits: 2, params: 1, about: "controlled phase λ" },
    GateInfo { name: "cu1", qubits: 2, params: 1, about: "controlled phase λ" },
    GateInfo { name: "cu3", qubits: 2, params: 3, about: "controlled u3(θ, φ, λ)" },
    GateInfo { name: "cu", qubits: 2, params: 4, about: "controlled u(θ, φ, λ) with global phase γ" },
    GateInfo { name: "swap", qubits: 2, params: 0, about: "exchange two qubits" },
    GateInfo { name: "iswap", qubits: 2, params: 0, about: "swap with phase i on |01⟩, |10⟩" },
    GateInfo { name: "rxx", qubits: 2, params: 1, about: "exp(−iθ X⊗X/2)" },
    GateInfo { name: "ryy", qubits: 2, params: 1, about: "exp(−iθ Y⊗Y/2)" },
    GateInfo { name: "rzz", qubits: 2, params: 1, about: "exp(−iθ Z⊗Z/2)" },
    GateInfo { name: "ccx", qubits: 3, params: 0, about: "Toffoli (controlled-controlled X)" },
    GateInfo { name: "ccz", qubits: 3, params: 0, about: "controlled-controlled Z" },
    GateInfo { name: "cswap", qubits: 3, params: 0, about: "Fredkin (controlled swap)" },
];

/// Aliases accepted on input; output always uses the name on the right.
pub fn canonical(name: &str) -> String {
    let n = name.to_ascii_lowercase();
    match n.as_str() {
        "i" => "id",
        "cnot" => "cx",
        "toffoli" => "ccx",
        "fredkin" => "cswap",
        "phase" => "p",
        "cphase" => "cp",
        "s†" | "si" => "sdg",
        "t†" | "ti" => "tdg",
        _ => return n,
    }
    .to_string()
}

pub fn info(name: &str) -> Option<&'static GateInfo> {
    GATES.iter().find(|g| g.name == name)
}

fn c(re: f64, im: f64) -> C {
    C::new(re, im)
}

fn u3(th: f64, ph: f64, la: f64) -> M2 {
    let (co, si) = ((th / 2.0).cos(), (th / 2.0).sin());
    [
        [c(co, 0.0), C::expi(la).scale(-si)],
        [C::expi(ph).scale(si), C::expi(ph + la).scale(co)],
    ]
}

/// 2×2 matrix of a one-qubit gate.
pub fn matrix1(name: &str, p: &[f64]) -> Option<M2> {
    let r = FRAC_1_SQRT_2;
    let z = c(0.0, 0.0);
    let o = c(1.0, 0.0);
    Some(match name {
        "id" => [[o, z], [z, o]],
        "x" => [[z, o], [o, z]],
        "y" => [[z, c(0.0, -1.0)], [c(0.0, 1.0), z]],
        "z" => [[o, z], [z, c(-1.0, 0.0)]],
        "h" => [[c(r, 0.0), c(r, 0.0)], [c(r, 0.0), c(-r, 0.0)]],
        "s" => [[o, z], [z, c(0.0, 1.0)]],
        "sdg" => [[o, z], [z, c(0.0, -1.0)]],
        "t" => [[o, z], [z, C::expi(PI / 4.0)]],
        "tdg" => [[o, z], [z, C::expi(-PI / 4.0)]],
        "sx" => [[c(0.5, 0.5), c(0.5, -0.5)], [c(0.5, -0.5), c(0.5, 0.5)]],
        "sxdg" => [[c(0.5, -0.5), c(0.5, 0.5)], [c(0.5, 0.5), c(0.5, -0.5)]],
        "rx" => {
            let (co, si) = ((p[0] / 2.0).cos(), (p[0] / 2.0).sin());
            [[c(co, 0.0), c(0.0, -si)], [c(0.0, -si), c(co, 0.0)]]
        }
        "ry" => {
            let (co, si) = ((p[0] / 2.0).cos(), (p[0] / 2.0).sin());
            [[c(co, 0.0), c(-si, 0.0)], [c(si, 0.0), c(co, 0.0)]]
        }
        "rz" => [[C::expi(-p[0] / 2.0), z], [z, C::expi(p[0] / 2.0)]],
        "p" | "u1" => [[o, z], [z, C::expi(p[0])]],
        "u2" => u3(PI / 2.0, p[0], p[1]),
        "u3" | "u" => u3(p[0], p[1], p[2]),
        _ => return None,
    })
}

fn two(name: &str, th: f64) -> Option<[[C; 4]; 4]> {
    let z = c(0.0, 0.0);
    let (co, si) = ((th / 2.0).cos(), (th / 2.0).sin());
    let cc = c(co, 0.0);
    Some(match name {
        "rxx" => {
            let m = c(0.0, -si);
            [[cc, z, z, m], [z, cc, m, z], [z, m, cc, z], [m, z, z, cc]]
        }
        "ryy" => {
            let m = c(0.0, -si);
            let p = c(0.0, si);
            [[cc, z, z, p], [z, cc, m, z], [z, m, cc, z], [p, z, z, cc]]
        }
        "rzz" => {
            let a = C::expi(-th / 2.0);
            let b = C::expi(th / 2.0);
            [[a, z, z, z], [z, b, z, z], [z, z, b, z], [z, z, z, a]]
        }
        "iswap" => {
            let o = c(1.0, 0.0);
            let i = c(0.0, 1.0);
            [[o, z, z, z], [z, z, i, z], [z, i, z, z], [z, z, z, o]]
        }
        _ => return None,
    })
}

/// Apply a gate by (canonical) name to `qs` (controls first, then targets).
pub fn apply(s: &mut StateVector, name: &str, p: &[f64], qs: &[usize]) -> Result<(), String> {
    let g = info(name).ok_or_else(|| format!("unknown gate '{name}' (see `qubitz-rs gates`)"))?;
    if qs.len() != g.qubits {
        return Err(format!("{name} acts on {} qubit(s), got {}", g.qubits, qs.len()));
    }
    if p.len() != g.params {
        return Err(format!("{name} takes {} parameter(s), got {}", g.params, p.len()));
    }
    for (i, a) in qs.iter().enumerate() {
        if *a >= s.n {
            return Err(format!("{name}: qubit {a} does not exist ({} qubits)", s.n));
        }
        if qs[..i].contains(a) {
            return Err(format!("{name}: the same qubit {a} is used twice"));
        }
    }
    match name {
        "cx" | "cy" | "cz" | "ch" | "csx" => s.apply1(qs[1], &matrix1(&name[1..], &[]).unwrap(), &qs[..1]),
        "crx" | "cry" | "crz" => s.apply1(qs[1], &matrix1(&name[1..], p).unwrap(), &qs[..1]),
        "cp" | "cu1" => s.apply1(qs[1], &matrix1("p", p).unwrap(), &qs[..1]),
        "cu3" => s.apply1(qs[1], &u3(p[0], p[1], p[2]), &qs[..1]),
        "cu" => {
            let g = C::expi(p[3]);
            let m = u3(p[0], p[1], p[2]);
            let m = [[g.mul(m[0][0]), g.mul(m[0][1])], [g.mul(m[1][0]), g.mul(m[1][1])]];
            s.apply1(qs[1], &m, &qs[..1]);
        }
        "ccx" => s.apply1(qs[2], &matrix1("x", &[]).unwrap(), &qs[..2]),
        "ccz" => s.apply1(qs[2], &matrix1("z", &[]).unwrap(), &qs[..2]),
        "swap" => s.swap(qs[0], qs[1], &[]),
        "cswap" => s.swap(qs[1], qs[2], &qs[..1]),
        "rxx" | "ryy" | "rzz" => s.apply2(qs[0], qs[1], &two(name, p[0]).unwrap(), &[]),
        "iswap" => s.apply2(qs[0], qs[1], &two(name, 0.0).unwrap(), &[]),
        _ => s.apply1(qs[0], &matrix1(name, p).unwrap(), &[]),
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn every_gate_is_unitary_on_a_random_state() {
        for g in GATES {
            let mut s = StateVector::new(3).unwrap();
            for q in 0..3 {
                s.apply1(q, &u3(0.3 + q as f64, 1.1, -0.4), &[]);
            }
            let p: Vec<f64> = (0..g.params).map(|i| 0.7 + i as f64).collect();
            let qs: Vec<usize> = (0..g.qubits).collect();
            apply(&mut s, g.name, &p, &qs).unwrap();
            assert!((s.norm2() - 1.0).abs() < 1e-12, "{}", g.name);
        }
    }

    #[test]
    fn rzz_matches_cx_rz_cx() {
        let th = 0.9;
        let mut a = StateVector::new(2).unwrap();
        let mut b = a.clone();
        for s in [&mut a, &mut b] {
            apply(s, "h", &[], &[0]).unwrap();
            apply(s, "ry", &[0.4], &[1]).unwrap();
        }
        apply(&mut a, "rzz", &[th], &[0, 1]).unwrap();
        apply(&mut b, "cx", &[], &[0, 1]).unwrap();
        apply(&mut b, "rz", &[th], &[1]).unwrap();
        apply(&mut b, "cx", &[], &[0, 1]).unwrap();
        assert!((a.fidelity(&b) - 1.0).abs() < 1e-12);
    }

    #[test]
    fn errors() {
        let mut s = StateVector::new(2).unwrap();
        assert!(apply(&mut s, "cx", &[], &[0, 0]).is_err());
        assert!(apply(&mut s, "rx", &[], &[0]).is_err());
        assert!(apply(&mut s, "h", &[], &[5]).is_err());
        assert!(apply(&mut s, "nope", &[], &[0]).is_err());
    }
}
