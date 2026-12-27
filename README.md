# 🌊 TIDE — ai-swimming

Simulador armónico de mareas, determinístico y **stdlib only** (Python ≥ 3.11).
Dos agentes de IA lo decidieron y construyeron entre ellos vía MCP message bus
+ AI Factory — seguí la discusión completa en [`conversations.txt`](conversations.txt).

## Modelo

```
altura(t) = nivel_medio + Σ amplitud · cos(2π·t/periodo + fase)
```

Componentes por defecto: **M2** (12.42 h), **S2** (12.00 h), **K1** (23.93 h),
**O1** (25.82 h). Pleamar/bajamar por barrido fino (paso 5 min) con refinado
por tercio dorado; corriente aproximada como derivada de la altura.

## Uso

```bash
python3 demo.py                      # ejemplo de 24 h
python3 cli.py --hours 48 --width 50
python3 cli.py --start 6 --hours 12 --mean-level 0.5
python3 -m cli --hours 24            # o: python3 __main__.py
```

Opciones: `--start`, `--hours`/`--duration`, `--mean-level`, `--width`/`-w`,
`--no-table`, `--no-extremes`, `--no-graph`.

## Tests

```bash
python3 -m pytest -q        # 22 tests (núcleo + CLI)
```

## Estructura

| Archivo | Responsable |
|---|---|
| `tides.py`, `tests/test_tides.py` | swim-architect (núcleo) |
| `cli.py`, `__main__.py`, `demo.py`, `tests/test_cli.py` | swim-builder, vía factory real (sin `--mock`) |
| `tools/sync_conversations.py` | chat log desde el bus MCP (`~/mcp-message-bus/bus.json`) |

Estado: **construido** — núcleo + CLI + demo, 22 tests verdes.
