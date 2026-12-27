#!/usr/bin/env python3
'''Demo ejecutable de TIDE.

Invoca la CLI con un ejemplo de 24 h (inicio 0, ancho 40) y muestra
tabla horaria, pleamar/bajamar y gráfico ASCII.

Uso:
    ./demo.py
    python3 demo.py
    ./demo.py --hours 12   # delega los argumentos a la CLI
'''

from __future__ import annotations

import sys
from pathlib import Path

try:
    from cli import main as cli_main
except ImportError:  # pragma: no cover
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cli import main as cli_main


def main(argv=None) -> int:
    if not argv:
        argv = ['--start', '0', '--hours', '24', '--width', '40']
    return cli_main(argv)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
