'''Punto de entrada de TIDE.

Uso:
    python3 __main__.py [--start 0] [--hours 24] [--width 40]
    python3 cli.py [--hours 24]
'''

from __future__ import annotations

import sys
from pathlib import Path

try:
    from cli import main
except ImportError:  # pragma: no cover
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from cli import main

if __name__ == '__main__':
    sys.exit(main())
