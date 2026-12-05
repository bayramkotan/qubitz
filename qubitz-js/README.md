<p align="center">
  <img src="https://raw.githubusercontent.com/bayramkotan/qubitz/main/src/qubitz/assets/icon.png" width="96" alt="qubitz icon">
</p>

# qubitz-js

**The qubit core of [qubitz](https://github.com/bayramkotan/qubitz) for JavaScript** — gates, the Bloch sphere and measurement,
with exactly the same numbers as the qubitz desktop app. No dependencies, ES module, Node 18+ and browsers.

[![npm](https://img.shields.io/npm/v/qubitz-js?color=D9601F)](https://www.npmjs.com/package/qubitz-js)
[![PyPI](https://img.shields.io/pypi/v/qubitz?label=desktop%20app&color=2F5BD3)](https://pypi.org/project/qubitz/)
[![licence](https://img.shields.io/badge/license-MIT-555)](https://github.com/bayramkotan/qubitz/blob/main/LICENSE)

![The qubitz desktop app](https://raw.githubusercontent.com/bayramkotan/qubitz/main/docs/screenshots/01-qubit.png)

## Install

```bash
npm install qubitz-js
```

## Use

```js
import { Qubit, GATES, rotateVector } from "qubitz-js";

const q = Qubit.zero().apply("H");   // superposition
q.probabilities();                   // [0.5, 0.5]
q.bloch();                           // [1, 0, 0]  — the arrow on the Bloch sphere
q.angles();                          // [θ, φ] in radians
q.sample(1000);                      // [≈500, ≈500] — 1000 fresh copies, q untouched
q.measure();                         // 0 or 1 — and q collapses

Qubit.fromAngles(Math.PI / 3, 0).probabilities()[1];   // 0.25
```

| API | What it does |
|---|---|
| `new Qubit(α, β)` · `Qubit.zero()` · `Qubit.one()` · `Qubit.fromAngles(θ, φ)` | create a state (normalised for you) |
| `q.apply("H")` | apply `X Y Z H S T` (chainable) |
| `q.probabilities()` · `q.bloch()` · `q.angles()` | read the state |
| `q.measure(random?)` · `q.sample(shots, random?)` | measure (collapses) / sample copies |
| `GATES[name]` | `{ matrix, axis, angle }` — every gate is a rotation of the Bloch sphere |
| `rotateVector(v, axis, angle)` | animate a gate on the sphere |

## Command line

```bash
npx qubitz-js state --gates H S
npx qubitz-js measure --theta 120 --shots 1000
npx qubitz-js gates
```

## The full app

The interactive course — seven modules from a single qubit to entanglement, Grover's search and decoherence, a circuit editor,
click-to-learn cards and three explanation levels — is a desktop app:

```bash
pip install qubitz && qubitz
```

or download a portable build from the [GitHub releases](https://github.com/bayramkotan/qubitz/releases/latest).

MIT © Bayram Kotan
