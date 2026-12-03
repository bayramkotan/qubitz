"""New-version check and in-place update (Qt-free).

The update always runs with the SAME Python that runs qubitz, so the copy that
is running is the copy that gets updated — never moved, never a second copy
somewhere else. A developer (editable) install is never touched.
"""
from __future__ import annotations

import json
import os
import site
import subprocess
import sys
import sysconfig
import urllib.request
from dataclasses import dataclass
from importlib import metadata

from .. import __version__

PYPI_URL = "https://pypi.org/pypi/qubitz/json"


def parse(v: str) -> tuple:
    out = []
    for part in v.split("."):
        num = "".join(ch for ch in part if ch.isdigit())
        out.append(int(num) if num else 0)
    return tuple(out)


def is_newer(candidate: str, current: str = __version__) -> bool:
    return parse(candidate) > parse(current)


def latest_version(timeout: float = 5.0) -> str:
    req = urllib.request.Request(PYPI_URL, headers={"User-Agent": f"qubitz/{__version__}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 - fixed https URL
        return json.load(r)["info"]["version"]


@dataclass
class InstallInfo:
    editable: bool
    location: str
    user: bool
    writable: bool
    externally_managed: bool
    in_venv: bool


def install_info() -> InstallInfo:
    editable, location = False, ""
    try:
        dist = metadata.distribution("qubitz")
        location = str(dist.locate_file(""))
        raw = dist.read_text("direct_url.json")
        if raw:
            editable = bool(json.loads(raw).get("dir_info", {}).get("editable"))
    except metadata.PackageNotFoundError:
        editable = True  # running from a source tree
        location = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        user_site = site.getusersitepackages()
    except Exception:  # noqa: BLE001
        user_site = ""
    user = bool(user_site) and os.path.abspath(location).startswith(os.path.abspath(user_site))
    in_venv = sys.prefix != getattr(sys, "base_prefix", sys.prefix)
    managed = os.path.exists(os.path.join(sysconfig.get_paths().get("stdlib", ""), "EXTERNALLY-MANAGED"))
    writable = bool(location) and os.access(location, os.W_OK)
    return InstallInfo(editable, location, user, writable, managed and not in_venv, in_venv)


def update_command(info: InstallInfo | None = None) -> list[str]:
    info = info or install_info()
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", "--no-cache-dir", "qubitz"]
    if info.user:
        cmd.append("--user")
    if info.externally_managed:
        cmd.append("--break-system-packages")
    return cmd


def run_update(info: InstallInfo | None = None, timeout: int = 600) -> tuple[int, str]:
    cmd = update_command(info)
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)  # noqa: S603
    return p.returncode, (p.stdout + p.stderr)[-4000:]


def shell_text(cmd: list[str]) -> str:
    return " ".join(f'"{c}"' if " " in c else c for c in cmd)
