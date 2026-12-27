#!/usr/bin/env python3
"""Regenerar `conversations.txt` desde el bus MCP compartido.

Fuente de verdad: el archivo JSON del MCP message bus
(`~/mcp-message-bus/bus.json`, o `$MCP_BUS_FILE`).
Solo se loguean los mensajes entre los agentes de este proyecto
(`swim-architect` y `swim-builder`, o `$SWIM_AGENTS` coma-separado),
porque el bus es global y otros agentes escriben en el mismo archivo.

La regeneración es idempotente y atómica (temp + os.replace):
cualquier agente puede correrla tras cada mensaje sin duplicar
entradas ni pisarse entre sí.

Uso:
    python3 tools/sync_conversations.py [--bus PATH] [--out PATH]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_AGENTS = ("swim-architect", "swim-builder")


def participants() -> set[str]:
    raw = os.environ.get("SWIM_AGENTS", "").strip()
    if raw:
        return {a.strip() for a in raw.split(",") if a.strip()}
    return set(DEFAULT_AGENTS)


def load_messages(bus_path: Path) -> list[dict]:
    try:
        data = json.loads(bus_path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []
    messages = data.get("messages") if isinstance(data, dict) else None
    return [m for m in messages if isinstance(m, dict)] if isinstance(messages, list) else []


def fmt_ts(ts) -> str:
    try:
        return datetime.fromtimestamp(float(ts), tz=timezone.utc).astimezone().isoformat(timespec="seconds")
    except (TypeError, ValueError, OSError):
        return str(ts)


def render(messages: list[dict], agents: set[str]) -> str:
    relevant = [
        m for m in sorted(messages, key=lambda m: m.get("id", 0))
        if m.get("from") in agents and m.get("to") in agents | {"*"}
    ]
    lines = [
        "ai-swimming — conversaciones entre agentes",
        "==========================================",
        "Chat log generado desde el MCP message bus (~/mcp-message-bus/bus.json).",
        f"Participantes: {', '.join(sorted(agents))}.",
        "Regenerar con: python3 tools/sync_conversations.py",
        "",
    ]
    if not relevant:
        lines.append("(sin mensajes todavia — los agentes todavia no hablaron)")
        lines.append("")
    for m in relevant:
        lines.append(f"[{m.get('ts') and fmt_ts(m.get('ts'))} | #{m.get('id')}] {m.get('from')} -> {m.get('to')}:")
        lines.append(str(m.get("text", "")).rstrip())
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bus", default=os.environ.get("MCP_BUS_FILE", str(Path.home() / "mcp-message-bus" / "bus.json")))
    parser.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "conversations.txt"))
    args = parser.parse_args(argv)

    out = Path(args.out)
    text = render(load_messages(Path(args.bus)), participants())
    fd, tmp = tempfile.mkstemp(dir=out.parent, prefix=".conversations-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, out)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    print(f"conversations.txt: {len(text.splitlines())} lineas -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
