"""Command line: `qubitz` / `qz`.

No arguments opens the window; arguments run the same features in the terminal.
"""
from __future__ import annotations

import argparse
import math
import sys

from . import __version__, i18n
from .core import GATES, Qubit, get_gate

_VERSION_FLAGS = {"-v", "-V", "--version", "--Version", "-version", "--v", "--V"}


def _prepare(args) -> Qubit:
    q = Qubit.from_angles(math.radians(args.theta), math.radians(args.phi))
    for g in args.gates or []:
        q.apply(get_gate(g))
    return q


def _print_state(q: Qubit) -> None:
    p0, p1 = q.probabilities()
    x, y, z = q.bloch()
    th, ph = q.angles()
    print(f"{i18n.t('cli.state')}:        |ψ⟩ = {q.ket()}")
    print(f"{i18n.t('cli.prob')}:  P(0) = {p0 * 100:6.2f}%   P(1) = {p1 * 100:6.2f}%")
    print(f"{i18n.t('cli.bloch')}: x = {x:+.3f}  y = {y:+.3f}  z = {z:+.3f}")
    print(f"{i18n.t('cli.angles')}:       θ = {math.degrees(th):6.1f}°   φ = {math.degrees(ph):6.1f}°")


def _bar(n: int, total: int, width: int = 40) -> str:
    k = round(width * n / total) if total else 0
    return "█" * k + "·" * (width - k)


def _add_state_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--theta", type=float, default=0.0, help="θ in degrees (default 0 = |0⟩)")
    p.add_argument("--phi", type=float, default=0.0, help="φ in degrees (default 0)")
    p.add_argument("--gates", "-g", nargs="*", metavar="GATE",
                   help=f"gates applied in order: {' '.join(GATES)}")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="qubitz",
        description="qubitz — learn how quantum computers work. "
                    "Run without arguments to open the window.")
    p.add_argument("--lang", choices=sorted(i18n.STRINGS), help="output language")
    sub = p.add_subparsers(dest="cmd")
    sub.add_parser("gui", help="open the window")
    s = sub.add_parser("state", help="show a qubit's state, probabilities and Bloch vector")
    _add_state_args(s)
    m = sub.add_parser("measure", help="measure a qubit many times")
    _add_state_args(m)
    m.add_argument("--shots", "-n", type=int, default=1000)
    m.add_argument("--seed", type=int, default=None)
    sub.add_parser("gates", help="list the gates and what they do")
    up = sub.add_parser("update", help="check PyPI for a new version and update this installation")
    up.add_argument("--check", action="store_true", help="only check, do not install")
    th = sub.add_parser("theme", help="show the window themes, or choose one")
    th.add_argument("name", nargs="?", help="theme to use from the next start")
    return p


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if any(a in _VERSION_FLAGS for a in argv):
        print(f"qubitz {__version__}")
        return 0
    if not argv:
        return _gui()
    args = build_parser().parse_args(argv)
    if args.lang:
        i18n._lang = args.lang  # this run only; the saved setting is untouched
    if args.cmd in (None, "gui"):
        return _gui()
    if args.cmd == "update":
        return _update(args.check)
    if args.cmd == "theme":
        return _theme(args.name)
    if args.cmd == "gates":
        for name in GATES:
            print(f"  {i18n.t('gate.' + name)}")
        return 0
    try:
        q = _prepare(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    _print_state(q)
    if args.cmd == "measure":
        import numpy as np
        shots = max(1, args.shots)
        z, o = q.sample(shots, np.random.default_rng(args.seed))
        print()
        print(i18n.t("cli.measure", n=shots) + ":")
        print(f"  0 │{_bar(z, shots)}│ {z}")
        print(f"  1 │{_bar(o, shots)}│ {o}")
    return 0


def _update(check_only: bool) -> int:
    from .core import update as up
    try:
        latest = up.latest_version()
    except Exception as exc:  # noqa: BLE001 - network errors of every kind
        print(i18n.t("up.fail", e=exc), file=sys.stderr)
        return 1
    if not up.is_newer(latest):
        print(i18n.t("up.latest", v=__version__))
        return 0
    print(i18n.t("up.new", new=latest, cur=__version__))
    info = up.install_info()
    if info.editable:
        print(i18n.t("up.dev"))
        return 0
    cmd = up.update_command(info)
    if check_only or not info.writable:
        print(i18n.t("up.cmd"))
        print("  " + up.shell_text(cmd))
        return 0
    code, out = up.run_update(info)
    print(out)
    print(i18n.t("up.done") if code == 0 else i18n.t("up.err"))
    return code


def _theme(name: str | None) -> int:
    from . import settings
    from .gui import theme  # Qt-free module
    current = settings.get("theme", theme.DEFAULT)
    if name is None:
        for key in theme.THEMES:
            mark = "*" if key == current else " "
            print(f" {mark} {key:<10} {i18n.t('theme.' + key)}")
        return 0
    key = name.strip().lower()
    if key not in theme.THEMES:
        print(f"error: unknown theme: {name} (one of: {', '.join(theme.THEMES)})", file=sys.stderr)
        return 2
    settings.set("theme", key)
    print(f"{i18n.t('theme.label')}: {i18n.t('theme.' + key)}")
    return 0


def _gui() -> int:
    try:
        from .gui.app import run
    except ImportError as exc:  # PySide6 missing
        print(f"GUI unavailable ({exc}). Install with: pip install qubitz", file=sys.stderr)
        return 1
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
