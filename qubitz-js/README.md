# @bayramkotan/qubitz (JavaScript)

Single-qubit state-vector core from **[qubitz](https://github.com/bayramkotan/qubitz)** — the interactive app that teaches how quantum computers work.
Same gates and the same numbers as the Python app.

```bash
npm install @bayramkotan/qubitz
```

```js
import { Qubit } from "@bayramkotan/qubitz";

const q = Qubit.zero().apply("H");   // superposition
q.probabilities();                   // [0.5, 0.5]
q.bloch();                           // [1, 0, 0]
q.sample(1000);                      // [≈500, ≈500]
q.measure();                         // 0 or 1 — and the state collapses
```

Gates: `X Y Z H S T`. Each gate also carries `axis` and `angle` — its rotation on the Bloch sphere — and `rotateVector(v, axis, angle)` animates it.

### Command line

```bash
npx -p @bayramkotan/qubitz qubitz-js state --gates H S
npx -p @bayramkotan/qubitz qubitz-js measure --theta 120 --shots 1000
npx -p @bayramkotan/qubitz qubitz-js gates
```

The full desktop app (3D Bloch sphere, guided lessons): `pip install qubitz`.

MIT © Bayram Kotan
