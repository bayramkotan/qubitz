//! Reading circuits: OpenQASM 2.0, the common part of OpenQASM 3, and a one-line shorthand.
//!
//! Shorthand (`qubitz-rs run -e "h 0; cx 0 1; measure"`): one statement per `;` or line,
//! qubits are plain numbers, `measure` alone measures every qubit, `measure 2` measures
//! qubit 2 into bit 2, `measure 2 -> 0` into bit 0.

use crate::circuit::{Circuit, Op};
use crate::expr;
use crate::gates_n::{self, info};
use std::collections::HashMap;

/// Parse either OpenQASM or the shorthand (decided by the text).
pub fn parse_any(src: &str, qubits: Option<usize>) -> Result<Circuit, String> {
    let t = strip_comments(src);
    let low = t.to_ascii_lowercase();
    if low.contains("openqasm") || low.contains("qreg") || low.contains("qubit[") || low.contains("qubit ") && low.contains(';') && low.contains("include") {
        parse_qasm(&t)
    } else {
        parse_short(&t, qubits)
    }
}

fn strip_comments(s: &str) -> String {
    let mut out = String::with_capacity(s.len());
    let cs: Vec<char> = s.chars().collect();
    let mut i = 0;
    while i < cs.len() {
        if cs[i] == '/' && i + 1 < cs.len() && cs[i + 1] == '/' {
            while i < cs.len() && cs[i] != '\n' {
                i += 1;
            }
        } else if cs[i] == '/' && i + 1 < cs.len() && cs[i + 1] == '*' {
            i += 2;
            while i + 1 < cs.len() && !(cs[i] == '*' && cs[i + 1] == '/') {
                i += 1;
            }
            i += 2;
        } else if cs[i] == '#' && (i == 0 || cs[i - 1] == '\n') {
            while i < cs.len() && cs[i] != '\n' {
                i += 1;
            }
        } else {
            out.push(cs[i]);
            i += 1;
        }
    }
    out
}

// ---------------------------------------------------------------- shorthand
pub fn parse_short(src: &str, qubits: Option<usize>) -> Result<Circuit, String> {
    struct St {
        name: String,
        params: Vec<f64>,
        args: Vec<usize>,
        arrow: Option<usize>,
    }
    let mut sts = Vec::new();
    let mut maxq: Option<usize> = None;
    for raw in src.split([';', '\n']) {
        let line = raw.trim();
        if line.is_empty() {
            continue;
        }
        let (head, rest) = split_head(line);
        let (name, params) = split_params(&head)?;
        let params: Vec<f64> = params.iter().map(|p| expr::eval(p, &HashMap::new())).collect::<Result<_, _>>()?;
        let (args_s, arrow_s) = match rest.split_once("->") {
            Some((a, b)) => (a.to_string(), Some(b.to_string())),
            None => (rest.clone(), None),
        };
        let mut args = Vec::new();
        for tok in args_s.split(|c: char| c == ',' || c.is_whitespace()).filter(|t| !t.is_empty()) {
            let digits: String = tok.chars().filter(|c| c.is_ascii_digit()).collect();
            let q: usize = digits.parse().map_err(|_| format!("'{tok}' is not a qubit number in '{line}'"))?;
            maxq = Some(maxq.map_or(q, |m| m.max(q)));
            args.push(q);
        }
        let arrow = match arrow_s {
            Some(b) => {
                let d: String = b.chars().filter(|c| c.is_ascii_digit()).collect();
                Some(d.parse().map_err(|_| format!("bad bit after -> in '{line}'"))?)
            }
            None => None,
        };
        sts.push(St { name: gates_n::canonical(&name), params, args, arrow });
    }
    let n = qubits.unwrap_or(maxq.map_or(1, |m| m + 1));
    if let Some(m) = maxq {
        if m >= n {
            return Err(format!("qubit {m} is used but the circuit has {n} qubit(s)"));
        }
    }
    let mut c = Circuit::new(n, 0);
    let mut clbits = 0usize;
    for st in sts {
        match st.name.as_str() {
            "measure" | "m" => {
                if st.args.is_empty() {
                    for q in 0..n {
                        c.ops.push(Op::Measure { qubit: q, clbit: q });
                    }
                    clbits = clbits.max(n);
                } else {
                    for (k, &q) in st.args.iter().enumerate() {
                        let b = if k == 0 { st.arrow.unwrap_or(q) } else { q };
                        c.ops.push(Op::Measure { qubit: q, clbit: b });
                        clbits = clbits.max(b + 1);
                    }
                }
            }
            "reset" => {
                let qs = if st.args.is_empty() { (0..n).collect() } else { st.args.clone() };
                for q in qs {
                    c.ops.push(Op::Reset { qubit: q });
                }
            }
            "barrier" => c.ops.push(Op::Barrier { qubits: if st.args.is_empty() { (0..n).collect() } else { st.args.clone() } }),
            name => {
                let g = info(name).ok_or_else(|| format!("unknown gate '{name}' (see `qubitz-rs gates`)"))?;
                if g.qubits == 1 && st.args.len() > 1 {
                    // `h 0 1 2` applies H to each
                    for &q in &st.args {
                        c.gate(name, &st.params, &[q])?;
                    }
                } else if g.qubits == 1 && st.args.is_empty() {
                    for q in 0..n {
                        c.gate(name, &st.params, &[q])?;
                    }
                } else {
                    c.gate(name, &st.params, &st.args)?;
                }
            }
        }
    }
    c.clbits = clbits;
    if clbits > 0 {
        c.cregs = vec![("c".into(), 0, clbits)];
    }
    Ok(c)
}

fn split_head(line: &str) -> (String, String) {
    // the head is the name plus a balanced (...) right after it
    let cs: Vec<char> = line.chars().collect();
    let mut i = 0;
    while i < cs.len() && (cs[i].is_alphanumeric() || cs[i] == '_' || cs[i] == '†') {
        i += 1;
    }
    while i < cs.len() && cs[i] == ' ' && cs.get(i + 1) == Some(&'(') {
        i += 1;
    }
    if i < cs.len() && cs[i] == '(' {
        let mut depth = 0;
        while i < cs.len() {
            if cs[i] == '(' {
                depth += 1;
            } else if cs[i] == ')' {
                depth -= 1;
                if depth == 0 {
                    i += 1;
                    break;
                }
            }
            i += 1;
        }
    }
    (cs[..i].iter().collect::<String>().replace(' ', ""), cs[i..].iter().collect::<String>().trim().to_string())
}

fn split_params(head: &str) -> Result<(String, Vec<String>), String> {
    match head.find('(') {
        None => Ok((head.to_string(), Vec::new())),
        Some(i) => {
            if !head.ends_with(')') {
                return Err(format!("missing ')' in '{head}'"));
            }
            Ok((head[..i].to_string(), split_top(&head[i + 1..head.len() - 1], ',')))
        }
    }
}

fn split_top(s: &str, sep: char) -> Vec<String> {
    let mut out = Vec::new();
    let mut depth = 0i32;
    let mut cur = String::new();
    for ch in s.chars() {
        match ch {
            '(' | '[' => depth += 1,
            ')' | ']' => depth -= 1,
            _ => {}
        }
        if ch == sep && depth == 0 {
            out.push(cur.trim().to_string());
            cur.clear();
        } else {
            cur.push(ch);
        }
    }
    if !cur.trim().is_empty() {
        out.push(cur.trim().to_string());
    }
    out
}

// ---------------------------------------------------------------- OpenQASM
struct GateDef {
    params: Vec<String>,
    qargs: Vec<String>,
    body: Vec<String>,
}

struct Q {
    c: Circuit,
    qregs: HashMap<String, (usize, usize)>,
    cregs: HashMap<String, (usize, usize)>,
    defs: HashMap<String, GateDef>,
}

fn statements(src: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    let mut depth = 0;
    for ch in src.chars() {
        cur.push(ch);
        match ch {
            '{' => depth += 1,
            '}' => {
                depth -= 1;
                if depth == 0 {
                    out.push(cur.trim().to_string());
                    cur.clear();
                }
            }
            ';' if depth == 0 => {
                cur.pop();
                out.push(cur.trim().to_string());
                cur.clear();
            }
            _ => {}
        }
    }
    if !cur.trim().is_empty() {
        out.push(cur.trim().to_string());
    }
    out.into_iter().filter(|s| !s.is_empty()).collect()
}

pub fn parse_qasm(src: &str) -> Result<Circuit, String> {
    let mut q = Q { c: Circuit::default(), qregs: HashMap::new(), cregs: HashMap::new(), defs: HashMap::new() };
    for (k, st) in statements(src).iter().enumerate() {
        q.statement(st).map_err(|e| format!("statement {} `{}`: {e}", k + 1, shorten(st)))?;
    }
    if q.c.n == 0 {
        return Err("no qubits declared (qreg q[n]; or qubit[n] q;)".into());
    }
    Ok(q.c)
}

fn shorten(s: &str) -> String {
    let one: String = s.split_whitespace().collect::<Vec<_>>().join(" ");
    if one.chars().count() > 60 {
        format!("{}…", one.chars().take(60).collect::<String>())
    } else {
        one
    }
}

fn reg_decl(s: &str) -> Result<(String, usize), String> {
    // "name[n]"  or  "name"
    let s = s.trim();
    match s.find('[') {
        Some(i) => {
            let n: usize = s[i + 1..].trim_end_matches(']').trim().parse().map_err(|_| format!("bad size in '{s}'"))?;
            Ok((s[..i].trim().to_string(), n))
        }
        None => Ok((s.to_string(), 1)),
    }
}

impl Q {
    fn add_qreg(&mut self, name: String, n: usize) {
        let start = self.c.n;
        self.c.n += n;
        self.qregs.insert(name.clone(), (start, n));
        self.c.qregs.push((name, start, n));
    }
    fn add_creg(&mut self, name: String, n: usize) {
        let start = self.c.clbits;
        self.c.clbits += n;
        self.cregs.insert(name.clone(), (start, n));
        self.c.cregs.push((name, start, n));
    }

    fn statement(&mut self, st: &str) -> Result<(), String> {
        let (kw, rest) = match st.find(|c: char| c.is_whitespace() || c == '(' || c == '[') {
            Some(i) => (&st[..i], st[i..].trim()),
            None => (st, ""),
        };
        match kw {
            "OPENQASM" | "include" | "opaque" => Ok(()),
            "qreg" => {
                let (n, s) = reg_decl(rest)?;
                self.add_qreg(n, s);
                Ok(())
            }
            "creg" => {
                let (n, s) = reg_decl(rest)?;
                self.add_creg(n, s);
                Ok(())
            }
            "qubit" | "bit" => {
                // OpenQASM 3: qubit[3] q;  bit c;
                let (size, name) = if let Some(r) = st[kw.len()..].trim().strip_prefix('[') {
                    let (n, after) = r.split_once(']').ok_or("missing ']'")?;
                    (n.trim().parse::<usize>().map_err(|_| "bad size")?, after.trim().to_string())
                } else {
                    (1, rest.to_string())
                };
                if kw == "qubit" {
                    self.add_qreg(name, size);
                } else {
                    // `bit[2] c = measure q;` is not supported in one line: split it
                    let (nm, init) = match name.split_once('=') {
                        Some((a, b)) => (a.trim().to_string(), Some(b.trim().to_string())),
                        None => (name, None),
                    };
                    self.add_creg(nm.clone(), size);
                    if let Some(i) = init {
                        self.statement(&format!("{nm} = {i}"))?;
                    }
                }
                Ok(())
            }
            "gate" => self.gate_def(rest),
            "measure" => {
                let (a, b) = rest.split_once("->").ok_or("measure needs '-> creg'")?;
                self.measure(a, b)
            }
            "reset" => {
                for q in self.qubits_of(rest)? {
                    self.c.ops.push(Op::Reset { qubit: q });
                }
                Ok(())
            }
            "barrier" => {
                let mut qs = Vec::new();
                for a in split_top(rest, ',') {
                    qs.extend(self.qubits_of(&a)?);
                }
                if qs.is_empty() {
                    qs = (0..self.c.n).collect();
                }
                self.c.ops.push(Op::Barrier { qubits: qs });
                Ok(())
            }
            "if" => self.if_stmt(st),
            _ => {
                if let Some((lhs, rhs)) = st.split_once('=') {
                    if let Some(m) = rhs.trim().strip_prefix("measure") {
                        return self.measure(m, lhs);
                    }
                }
                let ops = self.call(st, &HashMap::new(), &HashMap::new())?;
                self.c.ops.extend(ops);
                Ok(())
            }
        }
    }

    fn if_stmt(&mut self, st: &str) -> Result<(), String> {
        let open = st.find('(').ok_or("if needs (creg == value)")?;
        let close = st.find(')').ok_or("missing ')' after if")?;
        let cond = &st[open + 1..close];
        let (reg, val) = cond.split_once("==").ok_or("if supports only (creg == value)")?;
        let reg = reg.trim();
        let value: u64 = val.trim().parse().map_err(|_| "if: the value must be a whole number")?;
        let bits: Vec<usize> = if let Some(&(start, n)) = self.cregs.get(reg) {
            (start..start + n).collect()
        } else {
            vec![self.clbit(reg)?]
        };
        let before = self.c.ops.len();
        self.statement(st[close + 1..].trim())?;
        let inner: Vec<Op> = self.c.ops.drain(before..).collect();
        for op in inner {
            self.c.ops.push(Op::If { bits: bits.clone(), value, op: Box::new(op) });
        }
        Ok(())
    }

    fn measure(&mut self, qs: &str, cs: &str) -> Result<(), String> {
        let qs = self.qubits_of(qs.trim())?;
        let cs = self.clbits_of(cs.trim())?;
        if qs.len() != cs.len() {
            return Err(format!("measure: {} qubit(s) into {} bit(s)", qs.len(), cs.len()));
        }
        for (q, c) in qs.into_iter().zip(cs) {
            self.c.ops.push(Op::Measure { qubit: q, clbit: c });
        }
        Ok(())
    }

    fn gate_def(&mut self, rest: &str) -> Result<(), String> {
        let open = rest.find('{').ok_or("gate definition needs { … }")?;
        let close = rest.rfind('}').ok_or("missing '}'")?;
        let head = rest[..open].trim();
        let body = &rest[open + 1..close];
        let (h, qargs) = split_head(head);
        let (name, params) = split_params(&h)?;
        let qargs: Vec<String> = qargs.split(',').map(|s| s.trim().to_string()).filter(|s| !s.is_empty()).collect();
        let body: Vec<String> = statements(body);
        let name = name.to_ascii_lowercase();
        if info(&name).is_some() {
            return Ok(()); // a definition of a built-in gate (e.g. from a pasted qelib1.inc): keep the built-in
        }
        self.defs.insert(name, GateDef { params, qargs, body });
        Ok(())
    }

    /// Expand one gate call (built-in or defined) into operations.
    fn call(&self, st: &str, vars: &HashMap<String, f64>, qmap: &HashMap<String, usize>) -> Result<Vec<Op>, String> {
        let (head, rest) = split_head(st);
        let (name, pexprs) = split_params(&head)?;
        let params: Vec<f64> = pexprs.iter().map(|p| expr::eval(p, vars)).collect::<Result<_, _>>()?;
        let name = match name.as_str() {
            "U" => "u".to_string(),
            "CX" => "cx".to_string(),
            n => gates_n::canonical(n),
        };
        // arguments: each is a list of qubits (a whole register broadcasts)
        let mut args: Vec<Vec<usize>> = Vec::new();
        for a in split_top(&rest, ',') {
            if let Some(&q) = qmap.get(a.as_str()) {
                args.push(vec![q]);
            } else {
                args.push(self.qubits_of(&a)?);
            }
        }
        let width = args.iter().map(Vec::len).max().unwrap_or(1);
        if args.iter().any(|a| a.len() != 1 && a.len() != width) {
            return Err("registers of different sizes in one gate".into());
        }
        let mut ops = Vec::new();
        for k in 0..width {
            let qs: Vec<usize> = args.iter().map(|a| if a.len() == 1 { a[0] } else { a[k] }).collect();
            if let Some(g) = info(&name) {
                if qs.len() != g.qubits || params.len() != g.params {
                    return Err(format!("{name} needs {} qubit(s) and {} parameter(s)", g.qubits, g.params));
                }
                ops.push(Op::Gate { name: name.clone(), params: params.clone(), qubits: qs });
            } else if let Some(d) = self.defs.get(&name) {
                if qs.len() != d.qargs.len() || params.len() != d.params.len() {
                    return Err(format!("{name} needs {} qubit(s) and {} parameter(s)", d.qargs.len(), d.params.len()));
                }
                let v: HashMap<String, f64> = d.params.iter().cloned().zip(params.iter().copied()).collect();
                let m: HashMap<String, usize> = d.qargs.iter().cloned().zip(qs.iter().copied()).collect();
                for b in &d.body {
                    if b.starts_with("barrier") {
                        continue;
                    }
                    ops.extend(self.call(b, &v, &m)?);
                }
            } else {
                return Err(format!("unknown gate '{name}'"));
            }
        }
        Ok(ops)
    }

    fn qubits_of(&self, a: &str) -> Result<Vec<usize>, String> {
        index_of(a.trim(), &self.qregs, "qubit register")
    }
    fn clbits_of(&self, a: &str) -> Result<Vec<usize>, String> {
        index_of(a.trim(), &self.cregs, "bit register")
    }
    fn clbit(&self, a: &str) -> Result<usize, String> {
        let v = self.clbits_of(a)?;
        if v.len() != 1 {
            return Err(format!("'{a}' is not a single bit"));
        }
        Ok(v[0])
    }
}

fn index_of(a: &str, regs: &HashMap<String, (usize, usize)>, what: &str) -> Result<Vec<usize>, String> {
    match a.find('[') {
        Some(i) => {
            let name = a[..i].trim();
            let &(start, n) = regs.get(name).ok_or_else(|| format!("unknown {what} '{name}'"))?;
            let idx = a[i + 1..].trim_end_matches(']').trim();
            let k: usize = idx.parse().map_err(|_| format!("bad index '{idx}'"))?;
            if k >= n {
                return Err(format!("{name}[{k}] is outside {name} (size {n})"));
            }
            Ok(vec![start + k])
        }
        None => {
            let &(start, n) = regs.get(a).ok_or_else(|| format!("unknown {what} '{a}'"))?;
            Ok((start..start + n).collect())
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::Rng;

    #[test]
    fn shorthand_bell() {
        let c = parse_any("h 0; cx 0 1; measure", None).unwrap();
        assert_eq!(c.n, 2);
        assert_eq!(c.clbits, 2);
        let r = c.run(1000, &mut Rng::seeded(2)).unwrap();
        assert!(r.counts.keys().all(|k| k == "00" || k == "11"));
    }

    #[test]
    fn shorthand_params_and_broadcast() {
        let c = parse_any("rx(pi/2) 0\nh 1 2\ncx 0,2", None).unwrap();
        assert_eq!(c.n, 3);
        assert_eq!(c.ops.len(), 4);
    }

    #[test]
    fn qasm2_with_custom_gate_and_broadcast() {
        let src = r#"
            OPENQASM 2.0;
            include "qelib1.inc";
            gate bell a, b { h a; cx a, b; }
            qreg q[2];
            creg c[2];
            bell q[0], q[1];
            barrier q;
            measure q -> c;
        "#;
        let c = parse_any(src, None).unwrap();
        assert_eq!((c.n, c.clbits), (2, 2));
        let r = c.run(500, &mut Rng::seeded(5)).unwrap();
        assert!(r.counts.keys().all(|k| k == "00" || k == "11"), "{:?}", r.counts);
    }

    #[test]
    fn qasm2_params_in_definition_and_if() {
        let src = "OPENQASM 2.0; include \"qelib1.inc\";\n\
                   gate myrot(t) a { rx(t/2) a; rx(t/2) a; }\n\
                   qreg q[2]; creg c[1]; creg d[1];\n\
                   myrot(pi) q[0];\n\
                   measure q[0] -> c[0];\n\
                   if(c==1) x q[1];\n\
                   measure q[1] -> d[0];";
        let c = parse_any(src, None).unwrap();
        let r = c.run(200, &mut Rng::seeded(9)).unwrap();
        assert_eq!(r.counts.get("11"), Some(&200), "{:?}", r.counts);
    }

    #[test]
    fn qasm3_basics() {
        let src = "OPENQASM 3.0;\ninclude \"stdgates.inc\";\nqubit[2] q;\nbit[2] c;\nh q[0];\ncx q[0], q[1];\nc = measure q;";
        let c = parse_any(src, None).unwrap();
        assert_eq!((c.n, c.clbits), (2, 2));
        assert_eq!(c.ops.iter().filter(|o| matches!(o, Op::Measure { .. })).count(), 2);
    }

    #[test]
    fn roundtrip_export() {
        let c = parse_any("h 0; rz(pi/4) 1; cx 0 1; iswap 0 1; ryy(0.3) 0 1; measure", None).unwrap();
        let back = parse_qasm(&c.to_qasm2()).unwrap();
        let a = c.statevector().unwrap();
        let b = back.statevector().unwrap();
        assert!((a.fidelity(&b) - 1.0).abs() < 1e-9);
    }

    #[test]
    fn errors_name_the_statement() {
        let e = parse_any("OPENQASM 2.0; qreg q[1]; foo q[0];", None).unwrap_err();
        assert!(e.contains("statement 3") && e.contains("foo"), "{e}");
        assert!(parse_any("OPENQASM 2.0; qreg q[1]; h q[3];", None).is_err());
    }
}
