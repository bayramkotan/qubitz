//! Circuits: building, running (state or shots), statistics, ASCII drawing and OpenQASM 2 export.

use crate::gates_n::{self, info};
use crate::sim::StateVector;
use crate::Rng;
use std::collections::BTreeMap;
use std::fmt::Write as _;

#[derive(Clone, Debug, PartialEq)]
pub enum Op {
    Gate { name: String, params: Vec<f64>, qubits: Vec<usize> },
    Measure { qubit: usize, clbit: usize },
    Reset { qubit: usize },
    Barrier { qubits: Vec<usize> },
    /// OpenQASM 2 `if (creg == value) op` — `bits` are the classical bits of the register, bit 0 first.
    If { bits: Vec<usize>, value: u64, op: Box<Op> },
}

impl Op {
    pub fn qubits(&self) -> Vec<usize> {
        match self {
            Op::Gate { qubits, .. } | Op::Barrier { qubits } => qubits.clone(),
            Op::Measure { qubit, .. } | Op::Reset { qubit } => vec![*qubit],
            Op::If { op, .. } => op.qubits(),
        }
    }
}

#[derive(Clone, Debug, Default)]
pub struct Circuit {
    pub n: usize,
    pub clbits: usize,
    pub ops: Vec<Op>,
    /// Register names for export / display: (name, first index, size).
    pub qregs: Vec<(String, usize, usize)>,
    pub cregs: Vec<(String, usize, usize)>,
}

/// Result of a shot-based run.
pub struct Counts {
    pub shots: u64,
    /// Classical bit string (clbit 0 first) → count.
    pub counts: BTreeMap<String, u64>,
    pub implicit_measure: bool,
}

impl Circuit {
    pub fn new(n: usize, clbits: usize) -> Self {
        Circuit {
            n,
            clbits,
            ops: Vec::new(),
            qregs: vec![("q".into(), 0, n)],
            cregs: if clbits > 0 { vec![("c".into(), 0, clbits)] } else { Vec::new() },
        }
    }

    pub fn gate(&mut self, name: &str, params: &[f64], qubits: &[usize]) -> Result<&mut Self, String> {
        let name = gates_n::canonical(name);
        let g = info(&name).ok_or_else(|| format!("unknown gate '{name}' (see `qubitz-rs gates`)"))?;
        if qubits.len() != g.qubits || params.len() != g.params {
            return Err(format!(
                "{name} needs {} qubit(s) and {} parameter(s), got {} and {}",
                g.qubits, g.params, qubits.len(), params.len()
            ));
        }
        if let Some(q) = qubits.iter().find(|&&q| q >= self.n) {
            return Err(format!("{name}: qubit {q} does not exist ({} qubits)", self.n));
        }
        self.ops.push(Op::Gate { name, params: params.to_vec(), qubits: qubits.to_vec() });
        Ok(self)
    }

    pub fn has_measure(&self) -> bool {
        self.ops.iter().any(|o| matches!(o, Op::Measure { .. }) || matches!(o, Op::If { op, .. } if matches!(**op, Op::Measure { .. })))
    }

    /// The state after all unitary operations (measurements, resets and barriers are skipped).
    pub fn statevector(&self) -> Result<StateVector, String> {
        let mut s = StateVector::new(self.n)?;
        for op in &self.ops {
            match op {
                Op::Gate { name, params, qubits } => gates_n::apply(&mut s, name, params, qubits)?,
                Op::Barrier { .. } | Op::Measure { .. } => {}
                Op::Reset { .. } | Op::If { .. } => {
                    return Err("this circuit has reset or if (…) — its state depends on measurement outcomes; use `run` with shots".into())
                }
            }
        }
        Ok(s)
    }

    /// Whether every measurement comes after the last gate on its qubit (then one state + sampling is exact).
    fn terminal_measurements(&self) -> bool {
        let mut measured = vec![false; self.n];
        for op in &self.ops {
            match op {
                Op::Measure { qubit, .. } => measured[*qubit] = true,
                Op::Barrier { .. } => {}
                Op::Gate { qubits, .. } => {
                    if qubits.iter().any(|&q| measured[q]) {
                        return false;
                    }
                }
                Op::Reset { .. } | Op::If { .. } => return false,
            }
        }
        true
    }

    /// Run `shots` times. Without measurements, every qubit is measured at the end.
    pub fn run(&self, shots: u64, rng: &mut Rng) -> Result<Counts, String> {
        let implicit = !self.has_measure();
        let mut counts: BTreeMap<String, u64> = BTreeMap::new();
        if implicit || self.terminal_measurements() {
            let s = {
                let mut c = self.clone();
                c.ops.retain(|o| !matches!(o, Op::Measure { .. }));
                c.statevector()?
            };
            let map: Vec<(usize, usize)> = if implicit {
                (0..self.n).map(|q| (q, q)).collect()
            } else {
                self.ops.iter().filter_map(|o| match o { Op::Measure { qubit, clbit } => Some((*qubit, *clbit)), _ => None }).collect()
            };
            let width = if implicit { self.n } else { self.clbits };
            for i in s.sample(shots, rng) {
                let mut bits = vec![b'0'; width];
                for &(q, c) in &map {
                    bits[c] = if s.bit(i, q) == 1 { b'1' } else { b'0' };
                }
                *counts.entry(String::from_utf8(bits).unwrap()).or_default() += 1;
            }
        } else {
            for _ in 0..shots {
                let mut s = StateVector::new(self.n)?;
                let mut cl = vec![0u8; self.clbits];
                for op in &self.ops {
                    exec(&mut s, &mut cl, op, rng)?;
                }
                let key: String = cl.iter().map(|&b| if b == 1 { '1' } else { '0' }).collect();
                *counts.entry(key).or_default() += 1;
            }
        }
        Ok(Counts { shots, counts, implicit_measure: implicit })
    }

    /// Unitary matrix (row = output basis index, column = input), for up to 10 qubits.
    pub fn unitary(&self) -> Result<Vec<Vec<crate::C>>, String> {
        if self.n > 10 {
            return Err("unitary: at most 10 qubits".into());
        }
        let dim = 1usize << self.n;
        let mut cols = Vec::with_capacity(dim);
        for k in 0..dim {
            let mut s = StateVector::new(self.n)?;
            s.amps[0] = crate::C::new(0.0, 0.0);
            s.amps[k] = crate::C::new(1.0, 0.0);
            for op in &self.ops {
                match op {
                    Op::Gate { name, params, qubits } => gates_n::apply(&mut s, name, params, qubits)?,
                    Op::Barrier { .. } => {}
                    _ => return Err("unitary: the circuit has measurements, resets or if (…) — remove them first".into()),
                }
            }
            cols.push(s.amps);
        }
        Ok((0..dim).map(|r| (0..dim).map(|c| cols[c][r]).collect()).collect())
    }

    /// Layers: each op goes to the first moment after the last op on any of its qubits.
    pub fn moments(&self) -> Vec<Vec<usize>> {
        let mut level = vec![0usize; self.n];
        let mut out: Vec<Vec<usize>> = Vec::new();
        for (k, op) in self.ops.iter().enumerate() {
            let mut qs = op.qubits();
            if let Op::If { .. } = op {
                qs = (0..self.n).collect();
            }
            if qs.len() > 1 {
                // a multi-qubit op blocks the wires between its outermost qubits too
                let (lo, hi) = (*qs.iter().min().unwrap(), *qs.iter().max().unwrap());
                qs = (lo..=hi).collect();
            }
            let m = qs.iter().map(|&q| level[q]).max().unwrap_or(0);
            if out.len() <= m {
                out.resize(m + 1, Vec::new());
            }
            out[m].push(k);
            for q in qs {
                level[q] = m + 1;
            }
        }
        out
    }

    pub fn depth(&self) -> usize {
        let mut c = self.clone();
        c.ops.retain(|o| !matches!(o, Op::Barrier { .. }));
        c.moments().len()
    }

    pub fn gate_counts(&self) -> BTreeMap<String, usize> {
        let mut m = BTreeMap::new();
        for op in &self.ops {
            let k = match op {
                Op::Gate { name, .. } => name.clone(),
                Op::Measure { .. } => "measure".into(),
                Op::Reset { .. } => "reset".into(),
                Op::Barrier { .. } => "barrier".into(),
                Op::If { .. } => "if".into(),
            };
            *m.entry(k).or_insert(0) += 1;
        }
        m
    }

    pub fn qubit_name(&self, q: usize) -> String {
        for (name, start, size) in &self.qregs {
            if q >= *start && q < start + size {
                return if self.qregs.len() == 1 && name == "q" { format!("q{q}") } else { format!("{name}[{}]", q - start) };
            }
        }
        format!("q{q}")
    }

    pub fn clbit_name(&self, b: usize) -> String {
        for (name, start, size) in &self.cregs {
            if b >= *start && b < start + size {
                return if *size == 1 { name.clone() } else if self.cregs.len() == 1 && name == "c" { format!("c{}", b - start) } else { format!("{name}[{}]", b - start) };
            }
        }
        format!("c{b}")
    }

    fn creg_of(&self, bits: &[usize]) -> String {
        for (name, start, size) in &self.cregs {
            if bits.len() == *size && bits.first() == Some(start) {
                return name.clone();
            }
        }
        bits.iter().map(|&b| self.clbit_name(b)).collect::<Vec<_>>().join(",")
    }

    /// Text drawing of the circuit.
    pub fn draw(&self) -> String {
        let moments = self.moments();
        let names: Vec<String> = (0..self.n).map(|q| self.qubit_name(q)).collect();
        let lw = names.iter().map(|s| s.chars().count()).max().unwrap_or(2);
        // rows: 2*n - 1 (wire rows and connector rows between them)
        let rows = 2 * self.n - 1;
        let mut grid: Vec<String> = (0..rows)
            .map(|r| if r % 2 == 0 { format!("{:>lw$}: ─", names[r / 2]) } else { " ".repeat(lw + 3) })
            .collect();
        for m in &moments {
            let mut cells: Vec<Option<String>> = vec![None; rows];
            let mut vert = vec![false; rows];
            for &k in m {
                let op = &self.ops[k];
                let (base, cond) = match op {
                    Op::If { op, value, bits } => (op.as_ref(), Some(format!(" if {}={value}", self.creg_of(bits)))),
                    o => (o, None),
                };
                match base {
                    Op::Gate { name, params, qubits } => {
                        let label = |n: &str| -> String {
                            let p = if params.is_empty() {
                                String::new()
                            } else {
                                format!("({})", params.iter().map(|v| fmt_angle(*v)).collect::<Vec<_>>().join(","))
                            };
                            let c = cond.clone().unwrap_or_default();
                            format!("{}{p}{c}", n.to_uppercase())
                        };
                        let (ctrl, tgt): (Vec<usize>, Vec<usize>) = match name.as_str() {
                            "cx" | "cy" | "cz" | "ch" | "csx" | "crx" | "cry" | "crz" | "cp" | "cu1" | "cu3" | "cu" => (vec![qubits[0]], vec![qubits[1]]),
                            "ccx" | "ccz" => (qubits[..2].to_vec(), vec![qubits[2]]),
                            "cswap" => (vec![qubits[0]], qubits[1..].to_vec()),
                            _ => (Vec::new(), qubits.clone()),
                        };
                        for &c in &ctrl {
                            cells[2 * c] = Some("●".into());
                        }
                        let tname = match name.as_str() {
                            "cx" | "ccx" => "⊕".to_string(),
                            "cz" | "ccz" => "●".to_string(),
                            "swap" | "cswap" => "╳".to_string(),
                            n if !ctrl.is_empty() => label(&n[if n.starts_with("cc") { 2 } else { 1 }..]),
                            n => label(n),
                        };
                        for &t in &tgt {
                            cells[2 * t] = Some(if tname.chars().count() > 1 { format!("[{tname}]") } else { tname.clone() });
                        }
                        if qubits.len() > 1 {
                            let lo = 2 * qubits.iter().min().unwrap();
                            let hi = 2 * qubits.iter().max().unwrap();
                            for (r, v) in vert.iter_mut().enumerate().take(hi).skip(lo + 1) {
                                *v = true;
                                if r % 2 == 0 && cells[r].is_none() {
                                    cells[r] = Some("┼".into());
                                }
                            }
                        }
                    }
                    Op::Measure { qubit, clbit } => cells[2 * qubit] = Some(format!("M→{}", self.clbit_name(*clbit))),
                    Op::Reset { qubit } => cells[2 * qubit] = Some("|0⟩".into()),
                    Op::Barrier { qubits } => {
                        for &q in qubits {
                            cells[2 * q] = Some("░".into());
                        }
                    }
                    Op::If { .. } => {}
                }
            }
            let w = cells.iter().flatten().map(|s| s.chars().count()).max().unwrap_or(1);
            for r in 0..rows {
                let cell = match &cells[r] {
                    Some(s) => center(s, w, if r % 2 == 0 { '─' } else { ' ' }),
                    None if r % 2 == 0 => "─".repeat(w),
                    None if vert[r] => center("│", w, ' '),
                    None => " ".repeat(w),
                };
                let pad = if r % 2 == 0 { "──" } else { "  " };
                grid[r].push_str(&cell);
                grid[r].push_str(pad);
            }
        }
        let mut out = grid.join("\n");
        out.push('\n');
        out
    }

    /// OpenQASM 2.0 text of the circuit.
    pub fn to_qasm2(&self) -> String {
        let mut s = String::from("OPENQASM 2.0;\ninclude \"qelib1.inc\";\n");
        let used: Vec<&str> = self.ops.iter().filter_map(|o| match o { Op::Gate { name, .. } => Some(name.as_str()), _ => None }).collect();
        if used.contains(&"iswap") {
            s.push_str("gate iswap a,b { s a; s b; h a; cx a,b; cx b,a; h b; }\n");
        }
        if used.contains(&"ryy") {
            s.push_str("gate ryy(theta) a,b { rx(pi/2) a; rx(pi/2) b; cx a,b; rz(theta) b; cx a,b; rx(-pi/2) a; rx(-pi/2) b; }\n");
        }
        if used.contains(&"ccz") {
            s.push_str("gate ccz a,b,c { h c; ccx a,b,c; h c; }\n");
        }
        let _ = writeln!(s, "qreg q[{}];", self.n);
        if self.clbits > 0 {
            let _ = writeln!(s, "creg c[{}];", self.clbits);
        }
        for op in &self.ops {
            let _ = writeln!(s, "{}", qasm_op(op, self));
        }
        s
    }
}

fn qasm_op(op: &Op, c: &Circuit) -> String {
    match op {
        Op::Gate { name, params, qubits } => {
            let p = if params.is_empty() { String::new() } else { format!("({})", params.iter().map(|v| fmt_param(*v)).collect::<Vec<_>>().join(",")) };
            let name = if name == "p" { "u1" } else if name == "cp" { "cu1" } else if name == "u" { "u3" } else { name.as_str() };
            format!("{name}{p} {};", qubits.iter().map(|q| format!("q[{q}]")).collect::<Vec<_>>().join(","))
        }
        Op::Measure { qubit, clbit } => format!("measure q[{qubit}] -> c[{clbit}];"),
        Op::Reset { qubit } => format!("reset q[{qubit}];"),
        Op::Barrier { qubits } => format!("barrier {};", qubits.iter().map(|q| format!("q[{q}]")).collect::<Vec<_>>().join(",")),
        Op::If { bits, value, op } => {
            let all = bits.len() == c.clbits && bits.iter().enumerate().all(|(i, &b)| i == b);
            let reg = if all { "c".to_string() } else { format!("c /* bits {bits:?} */") };
            format!("if({reg}=={value}) {}", qasm_op(op, c))
        }
    }
}

fn exec(s: &mut StateVector, cl: &mut [u8], op: &Op, rng: &mut Rng) -> Result<(), String> {
    match op {
        Op::Gate { name, params, qubits } => gates_n::apply(s, name, params, qubits),
        Op::Measure { qubit, clbit } => {
            cl[*clbit] = s.measure(*qubit, rng);
            Ok(())
        }
        Op::Reset { qubit } => {
            s.reset(*qubit, rng);
            Ok(())
        }
        Op::Barrier { .. } => Ok(()),
        Op::If { bits, value, op } => {
            // OpenQASM 2: the register's value is read with bit 0 as the least significant bit
            let v: u64 = bits.iter().enumerate().map(|(i, &b)| (cl[b] as u64) << i).sum();
            if v == *value {
                exec(s, cl, op, rng)?;
            }
            Ok(())
        }
    }
}

fn center(s: &str, w: usize, fill: char) -> String {
    let n = s.chars().count();
    let left = (w - n) / 2;
    let right = w - n - left;
    format!("{}{s}{}", fill.to_string().repeat(left), fill.to_string().repeat(right))
}

/// An angle as a multiple of π when it is one (π/2, −3π/4 …), else 3 decimals.
pub fn fmt_angle(v: f64) -> String {
    let k = v / std::f64::consts::PI;
    for den in [1i64, 2, 3, 4, 6, 8, 12, 16] {
        let num = k * den as f64;
        if (num - num.round()).abs() < 1e-9 && num.round() != 0.0 {
            let n = num.round() as i64;
            let sign = if n < 0 { "−" } else { "" };
            let a = n.unsigned_abs();
            let top = if a == 1 { "π".to_string() } else { format!("{a}π") };
            return if den == 1 { format!("{sign}{top}") } else { format!("{sign}{top}/{den}") };
        }
    }
    if v == 0.0 {
        return "0".into();
    }
    format!("{v:.3}")
}

/// A parameter for OpenQASM: `pi/2` when exact, otherwise full precision.
pub fn fmt_param(v: f64) -> String {
    let k = v / std::f64::consts::PI;
    for den in [1i64, 2, 3, 4, 6, 8, 12, 16] {
        let num = k * den as f64;
        if (num - num.round()).abs() < 1e-12 && num.round() != 0.0 {
            let n = num.round() as i64;
            let top = match n {
                1 => "pi".to_string(),
                -1 => "-pi".to_string(),
                _ => format!("{n}*pi"),
            };
            return if den == 1 { top } else { format!("{top}/{den}") };
        }
    }
    format!("{v}")
}

#[cfg(test)]
mod tests {
    use super::*;

    fn bell() -> Circuit {
        let mut c = Circuit::new(2, 2);
        c.gate("h", &[], &[0]).unwrap();
        c.gate("cx", &[], &[0, 1]).unwrap();
        c.ops.push(Op::Measure { qubit: 0, clbit: 0 });
        c.ops.push(Op::Measure { qubit: 1, clbit: 1 });
        c
    }

    #[test]
    fn bell_counts() {
        let r = bell().run(4000, &mut Rng::seeded(3)).unwrap();
        assert_eq!(r.counts.keys().cloned().collect::<Vec<_>>(), vec!["00", "11"]);
        let a = r.counts["00"];
        assert!(a > 1800 && a < 2200, "{a}");
    }

    #[test]
    fn mid_circuit_measure_and_if_teleport_like() {
        // measure q0 of |+>, then flip q1 only if c0 == 1: q1 always equals c0
        let mut c = Circuit::new(2, 2);
        c.gate("h", &[], &[0]).unwrap();
        c.ops.push(Op::Measure { qubit: 0, clbit: 0 });
        c.ops.push(Op::If { bits: vec![0], value: 1, op: Box::new(Op::Gate { name: "x".into(), params: vec![], qubits: vec![1] }) });
        c.ops.push(Op::Measure { qubit: 1, clbit: 1 });
        let r = c.run(500, &mut Rng::seeded(1)).unwrap();
        assert!(r.counts.keys().all(|k| k == "00" || k == "11"), "{:?}", r.counts);
    }

    #[test]
    fn depth_and_draw() {
        let c = bell();
        assert_eq!(c.depth(), 3);
        let d = c.draw();
        assert!(d.contains('●') && d.contains('⊕') && d.contains("M→c1"), "{d}");
    }

    #[test]
    fn unitary_of_cx() {
        let mut c = Circuit::new(2, 0);
        c.gate("cx", &[], &[0, 1]).unwrap();
        let u = c.unitary().unwrap();
        // |10> -> |11> (q0 is the left bit)
        assert!((u[3][2].re - 1.0).abs() < 1e-12 && u[2][2].abs2() < 1e-12);
    }

    #[test]
    fn angles() {
        assert_eq!(fmt_angle(std::f64::consts::PI / 2.0), "π/2");
        assert_eq!(fmt_angle(-3.0 * std::f64::consts::PI / 4.0), "−3π/4");
        assert_eq!(fmt_param(std::f64::consts::PI / 2.0), "pi/2");
        assert_eq!(fmt_param(0.123), "0.123");
    }
}
