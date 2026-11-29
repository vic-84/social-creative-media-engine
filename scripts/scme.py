#!/usr/bin/env python3
"""Punto de entrada de SCME. Uso: python scripts/scme.py <comando> [opciones]  (python scripts/scme.py -h)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from scme.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
