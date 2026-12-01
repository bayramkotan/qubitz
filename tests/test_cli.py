import pytest

from qubitz import __version__
from qubitz.cli import main


@pytest.mark.parametrize("flag", ["-v", "-V", "--version", "--Version"])
def test_version_flags(flag, capsys):
    assert main([flag]) == 0
    assert capsys.readouterr().out.strip() == f"qubitz {__version__}"


def test_state(capsys):
    assert main(["--lang", "en", "state", "--gates", "H"]) == 0
    out = capsys.readouterr().out
    assert "50.00%" in out and "x = +1.000" in out


def test_measure(capsys):
    assert main(["--lang", "en", "measure", "-g", "H", "-n", "200", "--seed", "1"]) == 0
    out = capsys.readouterr().out
    assert "200 measurements" in out


def test_bad_gate(capsys):
    assert main(["state", "--gates", "Q"]) == 2


def test_gates_list(capsys):
    assert main(["--lang", "tr", "gates"]) == 0
    assert "Hadamard" in capsys.readouterr().out


def test_theme_cli(tmp_path, monkeypatch, capsys):
    from qubitz import settings
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path))
    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr(settings, "_cache", None)
    assert main(["--lang", "en", "theme"]) == 0
    assert "* klasik" in capsys.readouterr().out
    assert main(["--lang", "en", "theme", "gece"]) == 0
    assert "Night" in capsys.readouterr().out
    monkeypatch.setattr(settings, "_cache", None)
    assert settings.get("theme") == "gece"
    assert main(["theme", "nope"]) == 2
