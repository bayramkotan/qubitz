<p align="center">
  <img src="https://raw.githubusercontent.com/bayramkotan/qubitz/main/src/qubitz/assets/icon.png" width="96" alt="qubitz icon">
</p>

# qubitz (Rust)

**A quantum circuit simulator and analysis CLI — the engine of [qubitz](https://github.com/bayramkotan/qubitz).**
n-qubit state vectors (up to 28 qubits), OpenQASM 2/3, shots with a seed, mid-circuit measurement and feed-forward,
expectation values, entanglement entropy, fidelity and unitaries. **No dependencies.**

[![crates.io](https://img.shields.io/crates/v/qubitz?color=1B1A17)](https://crates.io/crates/qubitz)
[![docs.rs](https://img.shields.io/docsrs/qubitz)](https://docs.rs/qubitz)
[![PyPI](https://img.shields.io/pypi/v/qubitz?label=desktop%20app&color=2F5BD3)](https://pypi.org/project/qubitz/)
[![licence](https://img.shields.io/badge/license-MIT-555)](https://github.com/bayramkotan/qubitz/blob/main/LICENSE)

## Install

```bash
cargo install qubitz          # the qubitz-rs command
```

or download `qubitz-rs` for Linux, Windows or macOS from the [GitHub releases](https://github.com/bayramkotan/qubitz/releases/latest).

## Command line

A circuit is an OpenQASM file, `-` for standard input, or a one-line shorthand:

```text
$ qubitz-rs run "h 0; cx 0 1; cx 1 2; measure" --shots 10000 --seed 7
3 qubit(s) · depth 4 · 10000 shots · seed 7

bits     count        %
111       5104   51.04%  ██████████████████████████████
000       4896   48.96%  ████████████████████████████▊
```

```text
$ qubitz-rs draw teleport.qasm
q0: ─[U3(1.100,0.400,0)]─────●───H───M→a─────────────────────────────────
                             │
q1: ──────────H───────────●──⊕──M→b──────────────────────────────────────
                          │
q2: ──────────────────────⊕───────────────[X if b=1]──[Z if a=1]──M→out──
```

| Command | What it gives |
|---|---|
| `run` | counts of `--shots` runs (`--seed`, `--top K`); measurement in the middle, `reset` and `if (c==k)` are simulated shot by shot |
| `state` | final amplitudes with probability and phase (`--all`, `--precision`) |
| `probs` | basis-state probabilities, or a marginal with `--on 0,2` |
| `expect` | expectation values: `'Z0 Z1'`, `'ZZI'`, Pauli sums `'0.5*Z0Z1 + 0.25*X0 - 1'` |
| `bloch` | ⟨X⟩ ⟨Y⟩ ⟨Z⟩ of every qubit's reduced state, purity Tr ρ², entropy |
| `entropy` | von Neumann entanglement entropy of any part of the register (`--cut 0,1`) |
| `fidelity` | \|⟨A\|B⟩\|² between two circuits' final states |
| `unitary` | the circuit's matrix (≤ 10 qubits) |
| `info` · `draw` | depth, gate counts, registers · text drawing |
| `qasm` | write OpenQASM 2.0 (from shorthand or OpenQASM 3), `-o file` |
| `gates` | the 40 gates: `x y z h s sdg t tdg sx sxdg rx ry rz p u1 u2 u3 u cx cy cz ch csx crx cry crz cp cu1 cu3 cu swap iswap rxx ryy rzz ccx ccz cswap` |

Every command takes `-f json` or `-f csv` for scripts, notebooks and papers. `qubitz-rs help <command>` explains each one.

**Conventions.** Basis labels list qubit 0 first, `|q0 q1 … q(n−1)⟩`; classical strings list bit 0 first
(Qiskit prints both the other way round). `if (c == k)` reads the register with bit 0 as the least significant bit, as OpenQASM 2 does.

**OpenQASM.** Version 2.0 with `qelib1.inc` names, custom `gate` definitions with parameters, register broadcasting
(`h q;`, `measure q -> c;`), `barrier`, `reset`, `if`; from version 3: `qubit[n] q;`, `bit[n] c;`, `c = measure q;`, `stdgates.inc` names.
Parameters are expressions: `pi/2`, `-3*pi/4`, `2^0.5`, `acos(1/3)`.

## Library

```rust
use qubitz::{qasm, Rng};

let c = qasm::parse_any("h 0; cx 0 1; measure", None).unwrap();
let counts = c.run(1000, &mut Rng::seeded(42)).unwrap().counts;    // {"00": …, "11": …}

let mut c = qubitz::Circuit::new(2, 0);
c.gate("h", &[], &[0]).unwrap().gate("cx", &[], &[0, 1]).unwrap();
let s = c.statevector().unwrap();
assert!((s.expect_pauli(&[(0, 'Z'), (1, 'Z')]) - 1.0).abs() < 1e-12);
assert!((s.entropy(&[0]).unwrap() - 1.0).abs() < 1e-9);         // one ebit
```

| API | What it does |
|---|---|
| `Circuit::new(n, clbits)` · `gate(name, params, qubits)` · `ops` | build a circuit (`Op::Gate`, `Measure`, `Reset`, `Barrier`, `If`) |
| `qasm::parse_any(text, qubits)` · `parse_qasm` · `parse_short` · `c.to_qasm2()` | read / write circuits |
| `c.run(shots, &mut rng)` · `c.statevector()` · `c.unitary()` | simulate |
| `c.depth()` · `c.gate_counts()` · `c.draw()` | inspect |
| `StateVector`: `probabilities` · `sample` · `measure` · `expect_pauli` · `bloch` · `reduced` · `entropy` · `purity` · `fidelity` | analyse |
| `Qubit` · `gates()` · `rotate_vector` | the single-qubit model of the desktop app (gates as Bloch-sphere rotations) |

## The full app

The interactive course — seven modules from a single qubit to entanglement, Grover's search and decoherence, a circuit editor,
click-to-learn cards and three explanation levels — is a desktop app:

```bash
pip install qubitz && qubitz
```

or download a portable build from the [GitHub releases](https://github.com/bayramkotan/qubitz/releases/latest).

MIT © Bayram Kotan
