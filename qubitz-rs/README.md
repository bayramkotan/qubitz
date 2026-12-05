<p align="center">
  <img src="https://raw.githubusercontent.com/bayramkotan/qubitz/main/src/qubitz/assets/icon.png" width="96" alt="qubitz icon">
</p>

# qubitz (Rust)

**The qubit core of [qubitz](https://github.com/bayramkotan/qubitz) for Rust** — gates, the Bloch sphere and measurement,
with exactly the same numbers as the qubitz desktop app. **No dependencies.**

[![crates.io](https://img.shields.io/crates/v/qubitz?color=1B1A17)](https://crates.io/crates/qubitz)
[![docs.rs](https://img.shields.io/docsrs/qubitz)](https://docs.rs/qubitz)
[![PyPI](https://img.shields.io/pypi/v/qubitz?label=desktop%20app&color=2F5BD3)](https://pypi.org/project/qubitz/)
[![licence](https://img.shields.io/badge/license-MIT-555)](https://github.com/bayramkotan/qubitz/blob/main/LICENSE)

![The qubitz desktop app](https://raw.githubusercontent.com/bayramkotan/qubitz/main/docs/screenshots/01-qubit.png)

## Add it

```bash
cargo add qubitz
```

## Use

```rust
use qubitz::{Qubit, Rng};

let mut q = Qubit::zero();
q.apply("H").unwrap();                 // superposition
let (p0, p1) = q.probabilities();      // (0.5, 0.5)
let [x, y, z] = q.bloch();             // [1, 0, 0] — the arrow on the Bloch sphere
let mut rng = Rng::from_time();        // or Rng::seeded(42) for repeatable runs
let (zeros, ones) = q.sample(1000, &mut rng);   // 1000 fresh copies, q untouched
let r = q.measure(&mut rng);           // 0 or 1 — and q collapses
```

| API | What it does |
|---|---|
| `Qubit::new(α, β)` · `zero()` · `one()` · `from_angles(θ, φ)` | create a state (normalised for you) |
| `q.apply("H")` · `q.apply_gate(&g)` | apply `X Y Z H S T` |
| `q.probabilities()` · `q.bloch()` · `q.angles()` | read the state |
| `q.measure(&mut rng)` · `q.sample(shots, &mut rng)` | measure (collapses) / sample copies |
| `gates()` · `get_gate(name)` | each `Gate` has `matrix`, `axis`, `angle` — a rotation of the Bloch sphere |
| `rotate_vector(v, axis, angle)` | animate a gate on the sphere |
| `Rng` | a tiny xorshift64* generator, so the crate needs nothing else |

## Command line

```bash
cargo install qubitz
qubitz-rs state --gates H S
qubitz-rs measure --theta 120 --shots 1000 --seed 7
qubitz-rs gates
```

## The full app

The interactive course — seven modules from a single qubit to entanglement, Grover's search and decoherence, a circuit editor,
click-to-learn cards and three explanation levels — is a desktop app:

```bash
pip install qubitz && qubitz
```

or download a portable build from the [GitHub releases](https://github.com/bayramkotan/qubitz/releases/latest).

MIT © Bayram Kotan
