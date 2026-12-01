# qubitz (Rust)

Single-qubit state-vector core from **[qubitz](https://github.com/bayramkotan/qubitz)** — the interactive app that teaches how quantum computers work.
Same gates and the same numbers as the Python app. No dependencies.

```toml
[dependencies]
qubitz = "0.0"
```

```rust
use qubitz::{Qubit, Rng};

let mut q = Qubit::zero();
q.apply("H").unwrap();                 // superposition
let (p0, p1) = q.probabilities();      // (0.5, 0.5)
let v = q.bloch();                     // [1, 0, 0]
let mut rng = Rng::from_time();
let (zeros, ones) = q.sample(1000, &mut rng);
let r = q.measure(&mut rng);           // 0 or 1 — and the state collapses
```

Gates: `X Y Z H S T`. Each `Gate` also carries `axis` and `angle` — its rotation on the Bloch sphere — and `rotate_vector` animates it.

### Command line

```bash
cargo install qubitz
qubitz-rs state --gates H S
qubitz-rs measure --theta 120 --shots 1000
qubitz-rs gates
```

The full desktop app (3D Bloch sphere, guided lessons): `pip install qubitz`.

MIT © Bayram Kotan
