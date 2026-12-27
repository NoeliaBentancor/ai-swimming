'''CLI para TIDE — simulador armónico de mareas.

Imprime, usando exclusivamente tides.py:
  - tabla horaria (hourly_series / height_at)
  - pleamar y bajamar (find_extremes)
  - gráfico ASCII (render_ascii)

Uso:
    python3 cli.py [--start 0] [--hours 24] [--mean-level 0] [--width 40]
    python3 -m cli [--hours 24]
    python3 __main__.py [--hours 24]
'''

from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from tides import current_at, find_extremes, height_at, hourly_series, render_ascii
except ImportError:  # pragma: no cover - cuando se importa desde otro cwd
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from tides import current_at, find_extremes, height_at, hourly_series, render_ascii


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='tide',
        description='TIDE — simulador armónico de mareas (determinístico, stdlib only).',
    )
    parser.add_argument('--start', type=float, default=0.0, help='Hora inicial (h) desde el origen. Por defecto: 0.0')
    parser.add_argument('--hours', '--duration', dest='hours', type=int, default=24, help='Cantidad de horas/puntos horarios a mostrar. Por defecto: 24')
    parser.add_argument('--mean-level', type=float, default=0.0, help='Nivel medio (m) sumado a la curva. Por defecto: 0.0')
    parser.add_argument('--width', '-w', type=int, default=40, help='Ancho del gráfico ASCII. Por defecto: 40')
    parser.add_argument('--no-table', action='store_true', help='No imprimir la tabla horaria.')
    parser.add_argument('--no-extremes', action='store_true', help='No imprimir pleamar/bajamar.')
    parser.add_argument('--no-graph', action='store_true', help='No imprimir el gráfico ASCII.')
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.hours < 1:
        parser.error('--hours debe ser >= 1')
    if args.width < 2:
        parser.error('--width debe ser >= 2')

    series = hourly_series(start=args.start, hours=args.hours, mean_level=args.mean_level)

    print('TIDE — simulador de mareas')
    print(f'Inicio: {args.start:.2f}h | Horas: {args.hours} | Nivel medio: {args.mean_level:+.3f} m')
    print()

    if not args.no_table:
        print('Tabla horaria')
        print('Hora (h)   Altura (m)   Corriente (m/h)')
        print('-' * 38)
        for t, _h in series:
            altura = height_at(t, mean_level=args.mean_level)
            corriente = current_at(t, mean_level=args.mean_level)
            print(f'{t:6.2f}h  {altura:+.3f} m  {corriente:+.3f}')
        print()

    if not args.no_extremes:
        print('Pleamar / Bajamar')
        extremes = find_extremes(args.start, float(args.hours), mean_level=args.mean_level)
        if not extremes:
            print('(sin extremos en la ventana)')
        else:
            for t, kind, altura in extremes:
                print(f'{t:6.2f}h  {kind}  {altura:+.3f} m')
        print()

    if not args.no_graph:
        print('Gráfico ASCII')
        print(render_ascii(series, width=args.width))
        print()

    return 0


if __name__ == '__main__':
    sys.exit(main())
