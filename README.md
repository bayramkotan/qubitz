# ⚛ qubitz

**Learn how quantum computers work — by touching them.**

qubitz is an interactive, beginner-friendly quantum computing simulator for Windows, Linux and macOS.
No physics or maths background is needed: every idea comes with a guided step, a small task to try,
and a live 3D picture that reacts to what you do.

![qubitz — the qubit and the Bloch sphere](https://raw.githubusercontent.com/bayramkotan/qubitz/main/docs/screenshot.png)

## Features

- **Interactive 3D Bloch sphere** — drag to rotate, double-click to reset the view; the arrow leaves a trail so you can see the path a gate takes.
- **Animated gates** — X, Y, Z, H, S, T. Each gate shows the axis it turns the sphere around while the arrow moves.
- **Set the state yourself** — θ and φ sliders move the arrow anywhere on the sphere.
- **Live state readout** — amplitudes `α|0⟩ + β|1⟩`, angles, Bloch coordinates and probability bars.
- **Measurement** — measure once and watch the state collapse, or measure 1000 copies and see the histogram.
- **Guided lesson** — 8 steps from "what is a bit?" to superposition, measurement and phase, each with a task that ticks itself off when you solve it.
- **Click to learn** — click (or right-click) anything on the screen — a gate, a point of the sphere, the arrow, θ and φ, the amplitudes, the probability bars, the histogram — and a card explains it, with a demo button that shows it on the sphere and links to related ideas. **Explain mode** (F1) turns every click into an explanation. Words in the lessons open their cards too.
- **Three explanation levels** — Basic (everyday comparisons, no maths), Standard and Expert (matrices, Dirac notation, formulas); the lesson, the cards and the state panel all follow the level.
- **Glossary** — 32 concepts in one searchable window (Ctrl+G).
- **Menus and shortcuts** — File, View, Learn, Settings, Help; X/Y/Z/H/S/T apply gates, M measures, F1 explain mode, F11 full screen (Help → Keyboard shortcuts lists them all).
- **Settings and About** — language, theme, text size, explanation level, animation speed, update check at start.
- **Update check** — qubitz tells you when PyPI has a newer version and can update the copy you are running, where it is installed.
- **Turkish and English** interface, switchable live.
- **Seven themes**, switchable live from the header: Classic (the original dark look), Paper, Night, Nord, Amber, Lab and Rose — each new theme with its own bundled font pair (Fraunces, Inter, Sora, Outfit, Plus Jakarta Sans, Space Grotesk, IBM Plex Sans, Manrope, DM Sans, JetBrains Mono; all SIL Open Font License, licences in `src/qubitz/assets/fonts/licenses/`).
- **Command line** — the same simulator in the terminal.

## Install

```bash
pip install qubitz                # desktop app + CLI (Python)
npm install qubitz-js             # qubit core for JavaScript, CLI: qubitz-js
cargo install qubitz              # qubit core for Rust, CLI: qubitz-rs
```

| Registry | Package | Contents |
|---|---|---|
| [PyPI](https://pypi.org/project/qubitz/) | `qubitz` | full app: window + CLI (`qubitz`, `qz`) |
| [npm](https://www.npmjs.com/package/qubitz-js) | `qubitz-js` | single-qubit core (`Qubit`, gates, Bloch vector, measurement) + `qubitz-js` |
| [crates.io](https://crates.io/crates/qubitz) | `qubitz` | single-qubit core, no dependencies + `qubitz-rs` |

All three give the same numbers for the same gates.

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
qubitz theme                         # list themes; qubitz theme gece chooses one
qubitz update --check                # is there a newer version?
qubitz update                        # update this installation in place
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
