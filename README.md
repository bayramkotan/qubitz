# ⚛ qubitz

**Learn how quantum computers work — by touching them.**

qubitz is an interactive, beginner-friendly quantum computing simulator for Windows, Linux and macOS.
No physics or maths background is needed: every idea comes with a guided step, a small task to try,
and a live 3D picture that reacts to what you do.

![qubitz — the qubit and the Bloch sphere](https://raw.githubusercontent.com/bayramkotan/qubitz/main/docs/screenshot.png)

## Features (v0.0.1)

- **Interactive 3D Bloch sphere** — drag to rotate, double-click to reset the view; the arrow leaves a trail so you can see the path a gate takes.
- **Animated gates** — X, Y, Z, H, S, T. Each gate shows the axis it turns the sphere around while the arrow moves.
- **Set the state yourself** — θ and φ sliders move the arrow anywhere on the sphere.
- **Live state readout** — amplitudes `α|0⟩ + β|1⟩`, angles, Bloch coordinates and probability bars.
- **Measurement** — measure once and watch the state collapse, or measure 1000 copies and see the histogram.
- **Guided lesson** — 8 steps from "what is a bit?" to superposition, measurement and phase, each with a task that ticks itself off when you solve it.
- **Turkish and English** interface, switchable live.
- **Command line** — the same simulator in the terminal.

## Install

```bash
pip install qubitz
```

## Run

```bash
qubitz          # opens the window
qz              # short alias
```

### Command line

```bash
qubitz state --gates H S             # state, probabilities, Bloch vector
qubitz state --theta 120 --phi 45    # any point on the sphere (degrees)
qubitz measure --gates H --shots 1000
qubitz gates                         # what each gate does
qubitz --lang tr state -g H          # Turkish output
qubitz -v                            # version
```

## Roadmap

| Module | Topic | Status |
|---|---|---|
| 1 | Qubit and the Bloch sphere | ✅ v0.0.1 |
| 2 | Quantum gates | planned |
| 3 | Measurement and probability | planned |
| 4 | Entanglement (Bell states) | planned |
| 5 | Circuit editor (drag & drop) | planned |
| 6 | Algorithms — Deutsch–Jozsa, Grover, teleportation, QFT, Shor | planned |
| 7 | Noise and decoherence | planned |

qubitz uses its own small state-vector simulator written with NumPy, so every number on screen can be traced back to plain linear algebra.

## License

MIT © Bayram Kotan
