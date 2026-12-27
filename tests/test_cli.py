import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from cli import main
from tides import height_at
import demo


ROOT = Path(__file__).resolve().parents[1]
TABLE_ROW = re.compile(r'^\s*(\d+\.\d+)h\s+([+-]\d+\.\d+)\s*m')
EXTREME_ROW = re.compile(r'^\s*(\d+\.\d+)h\s+(pleamar|bajamar)\s+([+-]\d+\.\d+)\s*m$')


def table_rows(out):
    return [m for line in out.splitlines() if '|' not in line for m in [TABLE_ROW.match(line)] if m]


def test_main_default_returns_zero_and_prints_24_rows(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert 'Tabla horaria' in out
    rows = table_rows(out)
    assert len(rows) == 24
    assert float(rows[0].group(1)) == pytest.approx(0.0)
    assert float(rows[-1].group(1)) == pytest.approx(23.0)


def test_main_custom_start_and_hours(capsys):
    assert main(['--start', '2', '--hours', '3']) == 0
    out = capsys.readouterr().out
    rows = table_rows(out)
    assert [float(r.group(1)) for r in rows] == [2.0, 3.0, 4.0]


def test_main_prints_pleamar_and_bajamar(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert 'Pleamar / Bajamar' in out
    assert 'pleamar' in out
    assert 'bajamar' in out


def test_main_prints_ascii_graph(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert 'Gráfico ASCII' in out
    assert '#' in out
    assert '|' in out


def test_main_help_exits_zero(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(['--help'])
    assert excinfo.value.code == 0
    out = capsys.readouterr().out
    assert 'usage:' in out
    assert '--hours' in out


def test_main_invalid_hours_exits_nonzero(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(['--hours', '0'])
    assert excinfo.value.code != 0
    capsys.readouterr()


def test_main_invalid_width_exits_nonzero(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(['--width', '1'])
    assert excinfo.value.code != 0
    capsys.readouterr()


def test_main_no_graph_no_extremes_no_table_flags(capsys):
    assert main(['--no-graph']) == 0
    out = capsys.readouterr().out
    assert '#' not in out
    assert 'pleamar' in out or 'bajamar' in out

    assert main(['--no-extremes']) == 0
    out = capsys.readouterr().out
    assert 'Pleamar / Bajamar' not in out
    assert '#' in out

    assert main(['--no-table']) == 0
    out = capsys.readouterr().out
    assert 'Tabla horaria' not in out
    assert '#' in out


def test_main_mean_level_shifts_first_height(capsys):
    assert main(['--hours', '1', '--mean-level', '1.5']) == 0
    out = capsys.readouterr().out
    rows = table_rows(out)
    assert len(rows) == 1
    assert float(rows[0].group(2)) == pytest.approx(height_at(0.0, mean_level=1.5), abs=1e-3)


def test_main_extremes_heights_bounded_and_alternating(capsys):
    assert main([]) == 0
    out = capsys.readouterr().out
    section = out.split('Pleamar / Bajamar', 1)[1].split('Gráfico ASCII', 1)[0]
    extremes = [m for line in section.splitlines() if (m := EXTREME_ROW.match(line))]
    assert 3 <= len(extremes) <= 6
    kinds = [m.group(2) for m in extremes]
    assert all(a != b for a, b in zip(kinds, kinds[1:]))
    for m in extremes:
        assert -1.95 <= float(m.group(3)) <= 1.95


def test_demo_main_prints_24h_example(capsys):
    assert demo.main() == 0
    out = capsys.readouterr().out
    assert len(table_rows(out)) == 24
    assert 'pleamar' in out
    assert '#' in out


def test_cli_script_via_subprocess():
    result = subprocess.run([sys.executable, str(ROOT / 'cli.py'), '--hours', '2'], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0
    assert 'Tabla horaria' in result.stdout
    assert len(table_rows(result.stdout)) == 2


def test_main_script_via_subprocess():
    result = subprocess.run([sys.executable, str(ROOT / '__main__.py'), '--hours', '2'], cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0
    assert 'Tabla horaria' in result.stdout
    assert len(table_rows(result.stdout)) == 2
