"""TIDE — simulador armonico de mareas, deterministico, stdlib only.

Modelo: altura(t) = nivel_medio + sum(amplitud * cos(2*pi*t/periodo + fase))
Componentes clasicas de marea (periodos en horas):
  M2 12.42 h (principal lunar semidiurno), S2 12.00 h (solar semidiurno),
  K1 23.93 h (diurno), O1 25.82 h (diurno lunar).
API pura, sin I/O: la CLI vive en cli.py.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Constituent:
    name: str
    period_hours: float
    amplitude: float  # metros
    phase_deg: float = 0.0

    def __post_init__(self) -> None:
        if self.period_hours <= 0:
            raise ValueError("period_hours debe ser > 0")
        if self.amplitude < 0:
            raise ValueError("amplitude debe ser >= 0")


# Conjunto por defecto: un puerto mixto semidiurno-diurno.
DEFAULT_CONSTITUENTS: tuple[Constituent, ...] = (
    Constituent("M2", 12.4206012, 1.00, 0.0),
    Constituent("S2", 12.0, 0.42, 20.0),
    Constituent("K1", 23.93447213, 0.28, 45.0),
    Constituent("O1", 25.81933871, 0.22, 10.0),
)


def height_at(t_hours: float, constituents=DEFAULT_CONSTITUENTS,
              mean_level: float = 0.0) -> float:
    """Altura de la marea (m) a las t_hours horas desde el origen."""
    return mean_level + sum(
        c.amplitude * math.cos(2.0 * math.pi * t_hours / c.period_hours
                               + math.radians(c.phase_deg))
        for c in constituents
    )


def current_at(t_hours: float, constituents=DEFAULT_CONSTITUENTS,
               mean_level: float = 0.0, dt: float = 0.01) -> float:
    """Corriente aproximada (m/h): derivada central de la altura."""
    return (height_at(t_hours + dt, constituents, mean_level)
            - height_at(t_hours - dt, constituents, mean_level)) / (2.0 * dt)


def find_extremes(start: float = 0.0, hours: float = 24.0,
                  constituents=DEFAULT_CONSTITUENTS, mean_level: float = 0.0,
                  step: float = 5.0 / 60.0) -> list[tuple[float, str, float]]:
    """Pleamar/bajamar en [start, start+hours] por barrido con paso `step`.

    Devuelve [(t, 'pleamar'|'bajamar', altura)] detectados como cambio de
    signo de la derivada (con refine por tercio dorado local).
    """
    if hours <= 0 or step <= 0:
        raise ValueError("hours y step deben ser > 0")
    n = max(2, int(round(hours / step)) + 1)
    ts = [start + i * step for i in range(n)]
    hs = [height_at(t, constituents, mean_level) for t in ts]
    out: list[tuple[float, str, float]] = []
    for i in range(1, n - 1):
        if hs[i] >= hs[i - 1] and hs[i] >= hs[i + 1] and (
                hs[i] > hs[i - 1] or hs[i] > hs[i + 1]):
            t0 = _refine(ts[i - 1], ts[i + 1], constituents, mean_level,
                         maximize=True)
            out.append((t0, "pleamar", height_at(t0, constituents, mean_level)))
        elif hs[i] <= hs[i - 1] and hs[i] <= hs[i + 1] and (
                hs[i] < hs[i - 1] or hs[i] < hs[i + 1]):
            t0 = _refine(ts[i - 1], ts[i + 1], constituents, mean_level,
                         maximize=False)
            out.append((t0, "bajamar", height_at(t0, constituents, mean_level)))
    return out


def _refine(a: float, b: float, constituents, mean_level: float,
            maximize: bool, tol: float = 1e-6) -> float:
    """Busqueda de tercio dorado del extremo en [a, b]."""
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    c, d = b - gr * (b - a), a + gr * (b - a)
    while b - a > tol:
        fc = height_at(c, constituents, mean_level)
        fd = height_at(d, constituents, mean_level)
        if (fc < fd) == maximize:
            # El extremo esta en [c, b]: descartar el tercio izquierdo.
            a, c = c, d
            d = a + gr * (b - a)
        else:
            # El extremo esta en [a, d]: descartar el tercio derecho.
            b, d = d, c
            c = b - gr * (b - a)
    return (a + b) / 2.0


def hourly_series(start: float = 0.0, hours: int = 24,
                  constituents=DEFAULT_CONSTITUENTS,
                  mean_level: float = 0.0) -> list[tuple[float, float]]:
    """[(t, altura)] cada hora, `hours` puntos desde `start`."""
    if hours < 1:
        raise ValueError("hours debe ser >= 1")
    return [(start + float(i), height_at(start + float(i), constituents,
                                         mean_level))
            for i in range(hours)]


def render_ascii(series: list[tuple[float, float]], width: int = 40) -> str:
    """Grafico ASCII de una serie [(t, valor)]: '#' por valor, eje de 0."""
    if not series:
        return "(sin datos)"
    if width < 2:
        raise ValueError("width debe ser >= 2")
    lo, hi = min(v for _, v in series), max(v for _, v in series)
    if hi == lo:
        hi = lo + 1.0
    zero_row = int((0.0 - lo) / (hi - lo) * (width - 1)) if lo < 0 < hi else None
    lines = []
    for t, v in series:
        pos = int((v - lo) / (hi - lo) * (width - 1))
        bar = [" "] * width
        if zero_row is not None:
            lo_pos, hi_pos = min(zero_row, pos), max(zero_row, pos)
            for i in range(lo_pos, hi_pos + 1):
                bar[i] = "-" if i != pos else "#"
        else:
            for i in range(0, pos + 1):
                bar[i] = "#"
        lines.append(f"{t:6.2f}h |{''.join(bar)}| {v:+.3f} m")
    return "\n".join(lines)
