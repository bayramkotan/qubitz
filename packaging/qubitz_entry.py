"""Entry point for the portable builds (PyInstaller): same as the `qubitz` command."""
import sys

from qubitz.cli import main

if __name__ == "__main__":
    sys.exit(main())
