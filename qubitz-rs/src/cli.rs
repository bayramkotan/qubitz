//! The `qubitz-rs` command line.

use crate::circuit::{fmt_angle, Circuit, Counts};
use crate::sim::StateVector;
use crate::{qasm, Rng, C};
use std::fmt::Write as _;
use std::io::Read;

const HELP: &str = "\
qubitz-rs — quantum circuit simulator and analysis tool (the engine of qubitz)

USAGE
  qubitz-rs <command> <circuit> [options]

  <circuit> is an OpenQASM 2/3 file, '-' for standard input, or a shorthand string:
      qubitz-rs run \"h 0; cx 0 1; measure\"
  Basis labels list qubit 0 first (|q0 q1 …⟩); classical strings list bit 0 first.

COMMANDS
  run       simulate with shots and print the counts           --shots N --seed N --top K
  state     final state vector (amplitude, probability, phase) --all --precision N
  probs     probabilities of the basis states                   --on 0,2  (marginal)
  expect    expectation value of observables                    'Z0 Z1'  'ZZI'  '0.5*X0X1 - Z1'
  bloch     Bloch vector, purity and entropy of every qubit
  entropy   entanglement entropy of a part of the register      --cut 0,1
  fidelity  |⟨a|b⟩|² between the final states of two circuits   <circuit> <circuit>
  unitary   the circuit's unitary matrix (≤ 10 qubits)
  info      qubits, bits, depth, gate counts
  draw      text drawing of the circuit
  qasm      write the circuit as OpenQASM 2.0                   -o FILE
  gates     every supported gate
  help      this text, or `help <command>`

COMMON OPTIONS
  -e, --expr TEXT   circuit given inline (instead of a file)
  -n, --qubits N    number of qubits for a shorthand circuit (default: highest used + 1)
  -f, --format F    text (default), json or csv
  -v, --version     print the version
";

fn cmd_help(cmd: &str) -> Option<&'static str> {
    Some(match cmd {
        "run" => "qubitz-rs run <circuit> [--shots 1024] [--seed N] [--top K] [-f text|json|csv]\n\
                  Runs the circuit `shots` times. A circuit without `measure` is measured on every qubit at the end.\n\
                  Measurements in the middle, `reset` and `if (c==k)` are simulated shot by shot.\n\
                  example: qubitz-rs run \"h 0; cx 0 1; measure\" --shots 10000 --seed 7",
        "state" => "qubitz-rs state <circuit> [--all] [--precision 4] [-f text|json|csv]\n\
                    The state before measurement. Hides amplitudes below 1e-12 unless --all.",
        "probs" => "qubitz-rs probs <circuit> [--on 0,2] [-f …]\n  --on lists the qubits to keep (marginal distribution), in that order.",
        "expect" => "qubitz-rs expect <circuit> <observable> [<observable> …]\n\
                     Observables: 'Z0 Z1' (Pauli on named qubits), 'ZZI' (one letter per qubit),\n\
                     sums with coefficients: '0.5*Z0Z1 - 0.25*X0 + 1'.",
        "bloch" => "qubitz-rs bloch <circuit>\n  ⟨X⟩ ⟨Y⟩ ⟨Z⟩ of every qubit's reduced state, its length |r|, purity Tr ρ² and entropy S (bits).",
        "entropy" => "qubitz-rs entropy <circuit> [--cut 0,1]\n  Von Neumann entropy of the listed qubits; without --cut: every single qubit and the first half.",
        "fidelity" => "qubitz-rs fidelity <circuit A> <circuit B>\n  |⟨A|B⟩|² of the two final states (same number of qubits).",
        "unitary" => "qubitz-rs unitary <circuit> [--precision 3] [-f text|json|csv]",
        "info" => "qubitz-rs info <circuit> [-f text|json]",
        "draw" => "qubitz-rs draw <circuit>",
        "qasm" => "qubitz-rs qasm <circuit> [-o out.qasm]\n  Converts shorthand or OpenQASM 3 to OpenQASM 2.0.",
        "gates" => "qubitz-rs gates [-f text|json]",
        _ => return None,
    })
}

struct Args {
    pos: Vec<String>,
    opts: Vec<(String, Option<String>)>,
}

const VALUED: &[&str] = &["--shots", "-s", "--seed", "--format", "-f", "--expr", "-e", "--qubits", "-n", "--on", "--cut", "--precision", "-p", "--top", "-o", "--output", "--theta", "--phi"];

impl Args {
    fn parse(raw: &[String]) -> Self {
        let mut pos = Vec::new();
        let mut opts = Vec::new();
        let mut i = 0;
        while i < raw.len() {
            let a = &raw[i];
            if a.starts_with('-') && a.len() > 1 && a.parse::<f64>().is_err() {
                let (k, v) = match a.split_once('=') {
                    Some((k, v)) => (k.to_string(), Some(v.to_string())),
                    None if VALUED.contains(&a.as_str()) => {
                        i += 1;
                        (a.clone(), raw.get(i).cloned())
                    }
                    None => (a.clone(), None),
                };
                opts.push((k, v));
            } else {
                pos.push(a.clone());
            }
            i += 1;
        }
        Args { pos, opts }
    }
    fn get(&self, names: &[&str]) -> Option<&str> {
        self.opts.iter().rev().find(|(k, _)| names.contains(&k.as_str())).and_then(|(_, v)| v.as_deref())
    }
    fn flag(&self, names: &[&str]) -> bool {
        self.opts.iter().any(|(k, _)| names.contains(&k.as_str()))
    }
    fn num<T: std::str::FromStr>(&self, names: &[&str], default: T) -> Result<T, String> {
        match self.get(names) {
            Some(v) => v.parse().map_err(|_| format!("{}: '{v}' is not a valid number", names[0])),
            None => Ok(default),
        }
    }
    fn format(&self) -> Result<Fmt, String> {
        match self.get(&["--format", "-f"]).unwrap_or("text") {
            "text" | "txt" => Ok(Fmt::Text),
            "json" => Ok(Fmt::Json),
            "csv" => Ok(Fmt::Csv),
            f => Err(format!("unknown format '{f}' (text, json, csv)")),
        }
    }
}

#[derive(PartialEq, Clone, Copy)]
enum Fmt {
    Text,
    Json,
    Csv,
}

fn load(spec: &str, qubits: Option<usize>) -> Result<Circuit, String> {
    let text = if spec == "-" {
        let mut s = String::new();
        std::io::stdin().read_to_string(&mut s).map_err(|e| e.to_string())?;
        s
    } else if std::path::Path::new(spec).is_file() {
        std::fs::read_to_string(spec).map_err(|e| format!("{spec}: {e}"))?
    } else if spec.contains(';') || spec.contains(' ') || spec.contains('\n') {
        spec.to_string()
    } else if spec.ends_with(".qasm") {
        return Err(format!("{spec}: no such file"));
    } else {
        spec.to_string()
    };
    qasm::parse_any(&text, qubits)
}

fn circuit(a: &Args, index: usize) -> Result<Circuit, String> {
    let q = match a.get(&["--qubits", "-n"]) {
        Some(v) => Some(v.parse::<usize>().map_err(|_| format!("--qubits: '{v}' is not a number"))?),
        None => None,
    };
    if index == 0 {
        if let Some(e) = a.get(&["--expr", "-e"]) {
            return load_inline(e, q);
        }
    }
    let k = if a.get(&["--expr", "-e"]).is_some() { index - 1 } else { index };
    let spec = a.pos.get(1 + k).ok_or("no circuit given (a .qasm file, '-' or a string like \"h 0; cx 0 1\")")?;
    load(spec, q)
}

fn load_inline(e: &str, q: Option<usize>) -> Result<Circuit, String> {
    qasm::parse_any(e, q)
}

fn parse_list(s: &str, n: usize) -> Result<Vec<usize>, String> {
    let mut v = Vec::new();
    for t in s.split(',').map(str::trim).filter(|t| !t.is_empty()) {
        if let Some((a, b)) = t.split_once('-') {
            let (a, b): (usize, usize) = (a.parse().map_err(|_| format!("bad range '{t}'"))?, b.parse().map_err(|_| format!("bad range '{t}'"))?);
            v.extend(a..=b);
        } else {
            v.push(t.parse().map_err(|_| format!("'{t}' is not a qubit number"))?);
        }
    }
    if let Some(q) = v.iter().find(|&&q| q >= n) {
        return Err(format!("qubit {q} does not exist ({n} qubits)"));
    }
    Ok(v)
}

// ------------------------------------------------------------ JSON helpers
fn js(s: &str) -> String {
    let mut o = String::from("\"");
    for ch in s.chars() {
        match ch {
            '"' => o.push_str("\\\""),
            '\\' => o.push_str("\\\\"),
            '\n' => o.push_str("\\n"),
            c if (c as u32) < 0x20 => {
                let _ = write!(o, "\\u{:04x}", c as u32);
            }
            c => o.push(c),
        }
    }
    o.push('"');
    o
}

fn jf(v: f64) -> String {
    if v.is_finite() {
        let r = if v.abs() < 1e-15 { 0.0 } else { v };
        format!("{r}")
    } else {
        "null".into()
    }
}

fn cplx(z: C, p: usize) -> String {
    let re = if z.re.abs() < 0.5 * 10f64.powi(-(p as i32)) { 0.0 } else { z.re };
    let im = if z.im.abs() < 0.5 * 10f64.powi(-(p as i32)) { 0.0 } else { z.im };
    if im == 0.0 {
        format!("{re:.p$}")
    } else if re == 0.0 {
        format!("{im:.p$}i")
    } else {
        format!("{re:.p$}{}{:.p$}i", if im < 0.0 { "-" } else { "+" }, im.abs())
    }
}

fn bar(frac: f64, width: usize) -> String {
    let cells = frac * width as f64;
    let full = cells.floor() as usize;
    let parts = ["", "▏", "▎", "▍", "▌", "▋", "▊", "▉"];
    let rem = ((cells - full as f64) * 8.0).round() as usize;
    let mut s = "█".repeat(full.min(width));
    if full < width && rem > 0 {
        s.push_str(parts[rem.min(7)]);
    }
    s
}

// ------------------------------------------------------------ commands
pub fn main_with(raw: Vec<String>) -> i32 {
    match run(&raw) {
        Ok(out) => {
            print!("{out}");
            0
        }
        Err(e) => {
            eprintln!("qubitz-rs: {e}");
            2
        }
    }
}

pub fn run(raw: &[String]) -> Result<String, String> {
    let a = Args::parse(raw);
    if a.flag(&["-v", "-V", "--version", "--Version"]) && a.pos.is_empty() {
        return Ok(format!("qubitz-rs {}\n", env!("CARGO_PKG_VERSION")));
    }
    let cmd = a.pos.first().map(String::as_str).unwrap_or("help");
    if a.flag(&["-h", "--help"]) {
        return Ok(cmd_help(cmd).map(|s| format!("{s}\n")).unwrap_or_else(|| HELP.to_string()));
    }
    let fmt = a.format()?;
    match cmd {
        "help" => Ok(a.pos.get(1).and_then(|c| cmd_help(c)).map(|s| format!("{s}\n")).unwrap_or_else(|| HELP.to_string())),
        "version" => Ok(format!("qubitz-rs {}\n", env!("CARGO_PKG_VERSION"))),
        "gates" => Ok(gates(fmt)),
        "run" | "measure" if a.flag(&["--theta", "--phi", "--gates", "-g"]) => legacy(raw),
        "state" if a.flag(&["--theta", "--phi", "--gates", "-g"]) => legacy(raw),
        "run" => cmd_run(&a, fmt),
        "state" => cmd_state(&a, fmt),
        "probs" => cmd_probs(&a, fmt),
        "expect" => cmd_expect(&a, fmt),
        "bloch" => cmd_bloch(&a, fmt),
        "entropy" => cmd_entropy(&a, fmt),
        "fidelity" => cmd_fidelity(&a, fmt),
        "unitary" => cmd_unitary(&a, fmt),
        "info" => cmd_info(&a, fmt),
        "draw" => Ok(circuit(&a, 0)?.draw()),
        "qasm" => {
            let q = circuit(&a, 0)?.to_qasm2();
            match a.get(&["-o", "--output"]) {
                Some(path) => {
                    std::fs::write(path, &q).map_err(|e| format!("{path}: {e}"))?;
                    Ok(format!("wrote {path}\n"))
                }
                None => Ok(q),
            }
        }
        other => Err(format!("unknown command '{other}' — try `qubitz-rs help`")),
    }
}

fn gates(fmt: Fmt) -> String {
    let mut s = String::new();
    match fmt {
        Fmt::Json => {
            let items: Vec<String> = crate::gates_n::GATES
                .iter()
                .map(|g| format!("{{\"name\":{},\"qubits\":{},\"params\":{},\"about\":{}}}", js(g.name), g.qubits, g.params, js(g.about)))
                .collect();
            let _ = writeln!(s, "[{}]", items.join(","));
        }
        Fmt::Csv => {
            s.push_str("name,qubits,params,about\n");
            for g in crate::gates_n::GATES {
                let _ = writeln!(s, "{},{},{},\"{}\"", g.name, g.qubits, g.params, g.about);
            }
        }
        Fmt::Text => {
            let _ = writeln!(s, "{:<7} {:>6} {:>6}  {}", "gate", "qubits", "params", "");
            for g in crate::gates_n::GATES {
                let _ = writeln!(s, "{:<7} {:>6} {:>6}  {}", g.name, g.qubits, g.params, g.about);
            }
            s.push_str("\nalso: measure, reset, barrier, if (creg == value) …; aliases cnot, toffoli, fredkin, phase, cphase\n");
        }
    }
    s
}

fn cmd_run(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let shots: u64 = a.num(&["--shots", "-s"], 1024)?;
    if shots == 0 {
        return Err("--shots must be at least 1".into());
    }
    let seed: Option<u64> = match a.get(&["--seed"]) {
        Some(v) => Some(v.parse().map_err(|_| format!("--seed: '{v}' is not a whole number"))?),
        None => None,
    };
    let mut rng = seed.map(Rng::seeded).unwrap_or_else(Rng::from_time);
    let r = c.run(shots, &mut rng)?;
    let top: usize = a.num(&["--top"], usize::MAX)?;
    let mut rows: Vec<(&String, &u64)> = r.counts.iter().collect();
    rows.sort_by(|x, y| y.1.cmp(x.1).then(x.0.cmp(y.0)));
    rows.truncate(top);
    Ok(match fmt {
        Fmt::Json => {
            let counts: Vec<String> = r.counts.iter().map(|(k, v)| format!("{}:{v}", js(k))).collect();
            format!(
                "{{\"qubits\":{},\"clbits\":{},\"shots\":{},\"seed\":{},\"implicit_measure\":{},\"counts\":{{{}}}}}\n",
                c.n,
                if r.implicit_measure { c.n } else { c.clbits },
                shots,
                seed.map_or("null".to_string(), |s| s.to_string()),
                r.implicit_measure,
                counts.join(",")
            )
        }
        Fmt::Csv => {
            let mut s = String::from("bits,count,probability\n");
            for (k, v) in &rows {
                let _ = writeln!(s, "{k},{v},{}", **v as f64 / shots as f64);
            }
            s
        }
        Fmt::Text => run_text(&c, &r, &rows, seed),
    })
}

fn run_text(c: &Circuit, r: &Counts, rows: &[(&String, &u64)], seed: Option<u64>) -> String {
    let mut s = String::new();
    let _ = writeln!(
        s,
        "{} qubit(s) · depth {} · {} shots{}{}",
        c.n,
        c.depth(),
        r.shots,
        seed.map(|v| format!(" · seed {v}")).unwrap_or_default(),
        if r.implicit_measure { " · no measure in the circuit: all qubits measured at the end" } else { "" }
    );
    let max = rows.iter().map(|(_, v)| **v).max().unwrap_or(1) as f64;
    let w = rows.iter().map(|(k, _)| k.len()).max().unwrap_or(1).max(4);
    let _ = writeln!(s, "\n{:<w$}  {:>8}  {:>7}", "bits", "count", "%");
    for (k, v) in rows {
        let p = **v as f64 / r.shots as f64;
        let _ = writeln!(s, "{k:<w$}  {v:>8}  {:>6.2}%  {}", p * 100.0, bar(**v as f64 / max, 30));
    }
    if rows.len() < r.counts.len() {
        let _ = writeln!(s, "… {} more outcome(s)", r.counts.len() - rows.len());
    }
    s
}

fn cmd_state(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let st = c.statevector()?;
    let p: usize = a.num(&["--precision", "-p"], 4)?;
    let all = a.flag(&["--all"]);
    let rows: Vec<(usize, C)> = st.amps.iter().copied().enumerate().filter(|(_, z)| all || z.abs2() > 1e-24).collect();
    Ok(match fmt {
        Fmt::Json => {
            let items: Vec<String> = rows
                .iter()
                .map(|(i, z)| format!("{{\"basis\":{},\"re\":{},\"im\":{},\"prob\":{}}}", js(&st.label(*i)), jf(z.re), jf(z.im), jf(z.abs2())))
                .collect();
            format!("{{\"qubits\":{},\"amplitudes\":[{}]}}\n", c.n, items.join(","))
        }
        Fmt::Csv => {
            let mut s = String::from("basis,re,im,probability,phase_deg\n");
            for (i, z) in &rows {
                let _ = writeln!(s, "{},{},{},{},{}", st.label(*i), jf(z.re), jf(z.im), jf(z.abs2()), jf(z.im.atan2(z.re).to_degrees()));
            }
            s
        }
        Fmt::Text => {
            let mut s = String::new();
            if c.has_measure() {
                s.push_str("(measurements are ignored: this is the state just before them)\n");
            }
            let w = c.n.max(5) + 2;
            let _ = writeln!(s, "{:<w$}  {:>22}  {:>8}  {:>8}", "basis", "amplitude", "prob", "phase");
            for (i, z) in rows {
                let ph = if z.abs2() > 1e-24 { fmt_angle(z.im.atan2(z.re)) } else { "—".into() };
                let _ = writeln!(s, "{:<w$}  {:>22}  {:>7.3}%  {:>8}", format!("|{}⟩", st.label(i)), cplx(z, p), z.abs2() * 100.0, ph);
            }
            s
        }
    })
}

fn cmd_probs(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let st = c.statevector()?;
    let on = match a.get(&["--on"]) {
        Some(l) => parse_list(l, c.n)?,
        None => (0..c.n).collect(),
    };
    let mut probs = vec![0.0; 1 << on.len()];
    for (i, z) in st.amps.iter().enumerate() {
        let k = on.iter().fold(0, |acc, &q| (acc << 1) | st.bit(i, q));
        probs[k] += z.abs2();
    }
    let label = |k: usize| -> String { (0..on.len()).map(|j| if (k >> (on.len() - 1 - j)) & 1 == 1 { '1' } else { '0' }).collect() };
    let rows: Vec<(String, f64)> = probs.iter().enumerate().filter(|(_, p)| **p > 1e-15).map(|(k, p)| (label(k), *p)).collect();
    Ok(match fmt {
        Fmt::Json => {
            let items: Vec<String> = rows.iter().map(|(k, p)| format!("{}:{}", js(k), jf(*p))).collect();
            format!("{{\"qubits\":{:?},\"probabilities\":{{{}}}}}\n", on, items.join(","))
        }
        Fmt::Csv => {
            let mut s = String::from("bits,probability\n");
            for (k, p) in &rows {
                let _ = writeln!(s, "{k},{}", jf(*p));
            }
            s
        }
        Fmt::Text => {
            let mut s = String::new();
            let _ = writeln!(s, "qubits {:?} (left to right)\n", on);
            for (k, p) in &rows {
                let _ = writeln!(s, "|{k}⟩  {:>8.4}%  {}", p * 100.0, bar(*p, 30));
            }
            s
        }
    })
}

/// Observable = Σ coef · Pauli string.
pub fn parse_observable(src: &str, n: usize) -> Result<Vec<(f64, Vec<(usize, char)>)>, String> {
    let s = src.replace(' ', "");
    let mut terms = Vec::new();
    let mut cur = String::new();
    for (i, ch) in s.chars().enumerate() {
        if (ch == '+' || ch == '-') && i > 0 && !cur.ends_with(['e', 'E', '*']) {
            terms.push(std::mem::take(&mut cur));
        }
        cur.push(ch);
    }
    if !cur.is_empty() {
        terms.push(cur);
    }
    let mut out = Vec::new();
    for t in terms {
        let (coef, body) = match t.rsplit_once('*') {
            Some((c, b)) if !b.is_empty() && b.chars().next().unwrap().is_alphabetic() => {
                (crate::expr::eval(c, &Default::default())?, b.to_string())
            }
            _ => {
                if let Ok(v) = crate::expr::eval(&t, &Default::default()) {
                    out.push((v, Vec::new()));
                    continue;
                }
                let (sign, b) = match t.strip_prefix('-') {
                    Some(b) => (-1.0, b.to_string()),
                    None => (1.0, t.trim_start_matches('+').to_string()),
                };
                (sign, b)
            }
        };
        out.push((coef, pauli(&body, n)?));
    }
    if out.is_empty() {
        return Err(format!("empty observable '{src}'"));
    }
    Ok(out)
}

fn pauli(body: &str, n: usize) -> Result<Vec<(usize, char)>, String> {
    let b = body.to_ascii_uppercase();
    let b: String = b.chars().filter(|c| *c != '*' && *c != '⊗').collect();
    // 'ZZI' form: only letters, one per qubit
    if b.chars().all(|c| "IXYZ".contains(c)) {
        if b.len() != n {
            return Err(format!("'{body}' has {} letters but the circuit has {n} qubits (or write it as Z0 Z1)", b.len()));
        }
        return Ok(b.chars().enumerate().filter(|(_, c)| *c != 'I').collect());
    }
    // 'Z0X2' form
    let mut out = Vec::new();
    let cs: Vec<char> = b.chars().collect();
    let mut i = 0;
    while i < cs.len() {
        let p = cs[i];
        if !"IXYZ".contains(p) {
            return Err(format!("'{p}' in '{body}' is not a Pauli (I X Y Z)"));
        }
        i += 1;
        let st = i;
        while i < cs.len() && cs[i].is_ascii_digit() {
            i += 1;
        }
        let q: usize = cs[st..i].iter().collect::<String>().parse().map_err(|_| format!("'{p}' in '{body}' needs a qubit number, e.g. {p}0"))?;
        if q >= n {
            return Err(format!("qubit {q} in '{body}' does not exist ({n} qubits)"));
        }
        if p != 'I' {
            if out.iter().any(|(k, _)| *k == q) {
                return Err(format!("qubit {q} appears twice in '{body}'"));
            }
            out.push((q, p));
        }
    }
    Ok(out)
}

fn cmd_expect(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let st = c.statevector()?;
    let first = if a.get(&["--expr", "-e"]).is_some() { 1 } else { 2 };
    let obs: Vec<&String> = a.pos.iter().skip(first).collect();
    if obs.is_empty() {
        return Err("give at least one observable, e.g. 'Z0 Z1' or 'ZZ'".into());
    }
    let mut res = Vec::new();
    for o in obs {
        let terms = parse_observable(o, c.n)?;
        let v: f64 = terms.iter().map(|(k, p)| k * if p.is_empty() { 1.0 } else { st.expect_pauli(p) }).sum();
        res.push((o.clone(), v));
    }
    Ok(match fmt {
        Fmt::Json => format!("{{{}}}\n", res.iter().map(|(o, v)| format!("{}:{}", js(o), jf(*v))).collect::<Vec<_>>().join(",")),
        Fmt::Csv => {
            let mut s = String::from("observable,value\n");
            for (o, v) in &res {
                let _ = writeln!(s, "\"{o}\",{}", jf(*v));
            }
            s
        }
        Fmt::Text => {
            let w = res.iter().map(|(o, _)| o.chars().count()).max().unwrap_or(1);
            res.iter().map(|(o, v)| format!("⟨{o}⟩{}  = {:+.6}\n", " ".repeat(w - o.chars().count()), if v.abs() < 1e-12 { 0.0 } else { *v })).collect()
        }
    })
}

fn qubit_stats(st: &StateVector, q: usize) -> ([f64; 3], f64, f64, f64) {
    let b = st.bloch(q).map(|v| if v.abs() < 1e-12 { 0.0 } else { v });
    let r = (b[0] * b[0] + b[1] * b[1] + b[2] * b[2]).sqrt().min(1.0);
    let purity = (1.0 + r * r) / 2.0;
    let h = |p: f64| if p <= 1e-15 { 0.0 } else { -p * p.log2() };
    let ent = h((1.0 + r) / 2.0) + h((1.0 - r) / 2.0);
    (b, r, purity, ent)
}

fn cmd_bloch(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let st = c.statevector()?;
    let rows: Vec<_> = (0..c.n).map(|q| (q, qubit_stats(&st, q))).collect();
    Ok(match fmt {
        Fmt::Json => {
            let items: Vec<String> = rows
                .iter()
                .map(|(q, (b, r, p, e))| format!("{{\"qubit\":{q},\"x\":{},\"y\":{},\"z\":{},\"r\":{},\"purity\":{},\"entropy\":{}}}", jf(b[0]), jf(b[1]), jf(b[2]), jf(*r), jf(*p), jf(*e)))
                .collect();
            format!("[{}]\n", items.join(","))
        }
        Fmt::Csv => {
            let mut s = String::from("qubit,x,y,z,r,purity,entropy\n");
            for (q, (b, r, p, e)) in &rows {
                let _ = writeln!(s, "{q},{},{},{},{},{},{}", jf(b[0]), jf(b[1]), jf(b[2]), jf(*r), jf(*p), jf(*e));
            }
            s
        }
        Fmt::Text => {
            let mut s = format!("{:<6} {:>8} {:>8} {:>8} {:>7} {:>7} {:>8}\n", "qubit", "⟨X⟩", "⟨Y⟩", "⟨Z⟩", "|r|", "Tr ρ²", "S (bits)");
            for (q, (b, r, p, e)) in &rows {
                let _ = writeln!(s, "{:<6} {:>+8.4} {:>+8.4} {:>+8.4} {:>7.4} {:>7.4} {:>8.4}", c.qubit_name(*q), b[0], b[1], b[2], r, p, e);
            }
            if rows.iter().any(|(_, (_, r, _, _))| *r < 0.999) {
                s.push_str("|r| < 1: that qubit is entangled with the others (its own state is mixed)\n");
            }
            s
        }
    })
}

fn cmd_entropy(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let st = c.statevector()?;
    let cuts: Vec<Vec<usize>> = match a.get(&["--cut"]) {
        Some(l) => vec![parse_list(l, c.n)?],
        None => {
            let mut v: Vec<Vec<usize>> = (0..c.n).map(|q| vec![q]).collect();
            if c.n >= 3 {
                v.push((0..c.n / 2).collect());
            }
            v
        }
    };
    let mut res = Vec::new();
    for cut in cuts {
        let e = st.entropy(&cut)?;
        let p = st.purity(&cut);
        res.push((cut, e, p));
    }
    Ok(match fmt {
        Fmt::Json => format!(
            "[{}]\n",
            res.iter().map(|(c, e, p)| format!("{{\"qubits\":{c:?},\"entropy\":{},\"purity\":{}}}", jf(*e), jf(*p))).collect::<Vec<_>>().join(",")
        ),
        Fmt::Csv => {
            let mut s = String::from("qubits,entropy,purity\n");
            for (c, e, p) in &res {
                let _ = writeln!(s, "\"{}\",{},{}", c.iter().map(|q| q.to_string()).collect::<Vec<_>>().join(" "), jf(*e), jf(*p));
            }
            s
        }
        Fmt::Text => {
            let mut s = format!("{:<16} {:>10} {:>8}\n", "part", "S (bits)", "Tr ρ²");
            for (cut, e, p) in &res {
                let _ = writeln!(s, "{:<16} {:>10.6} {:>8.4}", format!("{cut:?}"), e, p);
            }
            s.push_str("S = 0: that part is not entangled with the rest; S = number of qubits in it: maximally entangled\n");
            s
        }
    })
}

fn cmd_fidelity(a: &Args, fmt: Fmt) -> Result<String, String> {
    let x = circuit(a, 0)?;
    let y = circuit(a, 1)?;
    if x.n != y.n {
        return Err(format!("the circuits have {} and {} qubits", x.n, y.n));
    }
    let f = x.statevector()?.fidelity(&y.statevector()?);
    Ok(match fmt {
        Fmt::Json => format!("{{\"fidelity\":{}}}\n", jf(f)),
        Fmt::Csv => format!("fidelity\n{}\n", jf(f)),
        Fmt::Text => format!("fidelity |⟨A|B⟩|² = {f:.10}\n"),
    })
}

fn cmd_unitary(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let u = c.unitary()?;
    let p: usize = a.num(&["--precision", "-p"], 3)?;
    Ok(match fmt {
        Fmt::Json => {
            let rows: Vec<String> = u.iter().map(|r| format!("[{}]", r.iter().map(|z| format!("[{},{}]", jf(z.re), jf(z.im))).collect::<Vec<_>>().join(","))).collect();
            format!("{{\"qubits\":{},\"unitary\":[{}]}}\n", c.n, rows.join(","))
        }
        Fmt::Csv => u.iter().map(|r| r.iter().map(|z| cplx(*z, p)).collect::<Vec<_>>().join(",") + "\n").collect(),
        Fmt::Text => {
            let cells: Vec<Vec<String>> = u.iter().map(|r| r.iter().map(|z| cplx(*z, p)).collect()).collect();
            let w = cells.iter().flatten().map(|s| s.chars().count()).max().unwrap_or(1);
            let mut s = format!("rows = output, columns = input; basis order {} … {}\n", "0".repeat(c.n), "1".repeat(c.n));
            for r in cells {
                let _ = writeln!(s, "[ {} ]", r.iter().map(|x| format!("{x:>w$}")).collect::<Vec<_>>().join("  "));
            }
            s
        }
    })
}

fn cmd_info(a: &Args, fmt: Fmt) -> Result<String, String> {
    let c = circuit(a, 0)?;
    let counts = c.gate_counts();
    let two_q = c.ops.iter().filter(|o| o.qubits().len() >= 2 && !matches!(o, crate::circuit::Op::Barrier { .. })).count();
    Ok(match fmt {
        Fmt::Json | Fmt::Csv => format!(
            "{{\"qubits\":{},\"clbits\":{},\"ops\":{},\"depth\":{},\"multi_qubit_ops\":{},\"counts\":{{{}}}}}\n",
            c.n,
            c.clbits,
            c.ops.len(),
            c.depth(),
            two_q,
            counts.iter().map(|(k, v)| format!("{}:{v}", js(k))).collect::<Vec<_>>().join(",")
        ),
        Fmt::Text => {
            let mut s = String::new();
            let _ = writeln!(s, "qubits           {}", c.n);
            let _ = writeln!(s, "classical bits   {}", c.clbits);
            let _ = writeln!(s, "operations       {}", c.ops.len());
            let _ = writeln!(s, "depth            {}", c.depth());
            let _ = writeln!(s, "multi-qubit ops  {two_q}");
            let _ = writeln!(s, "registers        {}", c.qregs.iter().chain(c.cregs.iter()).map(|(n, _, k)| format!("{n}[{k}]")).collect::<Vec<_>>().join(" "));
            let _ = writeln!(s, "gate counts      {}", counts.iter().map(|(k, v)| format!("{k}×{v}")).collect::<Vec<_>>().join("  "));
            s
        }
    })
}

/// The v0.0.1–v0.0.8 single-qubit commands: `state|measure --theta --phi --gates …`.
fn legacy(raw: &[String]) -> Result<String, String> {
    use crate::Qubit;
    let a = Args::parse(raw);
    let cmd = a.pos.first().map(String::as_str).unwrap_or("state");
    let theta: f64 = a.num(&["--theta"], 0.0)?;
    let phi: f64 = a.num(&["--phi"], 0.0)?;
    let mut q = Qubit::from_angles(theta.to_radians(), phi.to_radians());
    if let Some(i) = raw.iter().position(|x| x == "--gates" || x == "-g") {
        for g in raw[i + 1..].iter().take_while(|x| !x.starts_with('-')) {
            q.apply(g)?;
        }
    }
    let (p0, p1) = q.probabilities();
    let [x, y, z] = q.bloch();
    let (th, ph) = q.angles();
    let mut s = format!(
        "Probabilities:  P(0) = {:.2}%   P(1) = {:.2}%\nBloch vector: x = {x:+.3}  y = {y:+.3}  z = {z:+.3}\nAngles:       θ = {:.1}°   φ = {:.1}°\n",
        p0 * 100.0,
        p1 * 100.0,
        th.to_degrees(),
        ph.to_degrees()
    );
    if cmd == "measure" || cmd == "run" {
        let shots: u64 = a.num(&["--shots", "-s", "-n"], 1000)?;
        let mut rng = match a.get(&["--seed"]) {
            Some(v) => Rng::seeded(v.parse().map_err(|_| format!("--seed: '{v}' is not a number"))?),
            None => Rng::from_time(),
        };
        let (zeros, ones) = q.sample(shots.max(1), &mut rng);
        let _ = writeln!(s, "{shots} measurements: 0 → {zeros}, 1 → {ones}");
    }
    Ok(s)
}

#[cfg(test)]
mod tests {
    use super::*;

    fn cli(s: &[&str]) -> Result<String, String> {
        run(&s.iter().map(|x| x.to_string()).collect::<Vec<_>>())
    }

    #[test]
    fn run_bell_json_is_deterministic_with_seed() {
        let a = cli(&["run", "h 0; cx 0 1; measure", "--shots", "100", "--seed", "4", "-f", "json"]).unwrap();
        let b = cli(&["run", "-e", "h 0; cx 0 1; measure", "--shots=100", "--seed=4", "--format=json"]).unwrap();
        assert_eq!(a, b);
        assert!(a.contains("\"shots\":100") && a.contains("\"00\""), "{a}");
    }

    #[test]
    fn expect_forms_agree() {
        let x = cli(&["expect", "h 0; cx 0 1", "Z0 Z1", "ZZ", "0.5*X0X1 - 0.5*Y0Y1", "-f", "csv"]).unwrap();
        let vals: Vec<f64> = x.lines().skip(1).map(|l| l.rsplit(',').next().unwrap().parse().unwrap()).collect();
        assert!((vals[0] - 1.0).abs() < 1e-12 && (vals[1] - 1.0).abs() < 1e-12 && (vals[2] - 1.0).abs() < 1e-12, "{x}");
    }

    #[test]
    fn probs_marginal_and_entropy() {
        let p = cli(&["probs", "x 0; h 1", "--on", "0", "-f", "csv"]).unwrap();
        assert!(p.contains("1,1"), "{p}");
        let e = cli(&["entropy", "h 0; cx 0 1; cx 1 2", "--cut", "0", "-f", "json"]).unwrap();
        assert!(e.contains("\"entropy\":1") || e.contains("\"entropy\":0.99999"), "{e}");
    }

    #[test]
    fn help_info_draw_gates_qasm() {
        assert!(cli(&[]).unwrap().contains("COMMANDS"));
        assert!(cli(&["help", "run"]).unwrap().contains("--shots"));
        assert!(cli(&["info", "h 0; cx 0 1; measure"]).unwrap().contains("depth"));
        assert!(cli(&["draw", "h 0; cx 0 1"]).unwrap().contains('⊕'));
        assert!(cli(&["gates"]).unwrap().contains("cswap"));
        assert!(cli(&["qasm", "h 0; cx 0 1"]).unwrap().starts_with("OPENQASM 2.0;"));
        assert!(cli(&["-v"]).unwrap().starts_with("qubitz-rs "));
        assert!(cli(&["nope"]).is_err());
    }

    #[test]
    fn legacy_still_works() {
        let s = cli(&["state", "--theta", "90"]).unwrap();
        assert!(s.contains("P(0) = 50.00%"), "{s}");
    }

    #[test]
    fn fidelity_of_hzh_and_x() {
        let f = cli(&["fidelity", "h 0; z 0; h 0", "x 0", "-f", "csv"]).unwrap();
        let v: f64 = f.lines().nth(1).unwrap().parse().unwrap();
        assert!((v - 1.0).abs() < 1e-12);
    }
}
