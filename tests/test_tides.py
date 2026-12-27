import math
import pytest

from tides import (
    Constituent, DEFAULT_CONSTITUENTS, current_at, find_extremes,
    height_at, hourly_series, render_ascii,
)


def test_single_component_is_pure_cosine():
    c = (Constituent("M2", 12.0, 2.0, 0.0),)
    assert height_at(0.0, c) == pytest.approx(2.0)
    assert height_at(3.0, c) == pytest.approx(0.0, abs=1e-9)
    assert height_at(6.0, c) == pytest.approx(-2.0)
    assert height_at(12.0, c) == pytest.approx(2.0)


def test_mean_level_shifts_curve():
    c = (Constituent("M2", 12.0, 1.0),)
    assert height_at(0.0, c, mean_level=1.5) == pytest.approx(2.5)


def test_invalid_constituent_rejected():
    with pytest.raises(ValueError):
        Constituent("BAD", 0.0, 1.0)
    with pytest.raises(ValueError):
        Constituent("BAD", 12.0, -1.0)


def test_default_extremes_in_24h_are_alternating_and_bounded():
    ex = find_extremes(0.0, 24.0)
    assert 3 <= len(ex) <= 6
    kinds = [k for _, k, _ in ex]
    assert all(a != b for a, b in zip(kinds, kinds[1:]))
    for _, _, h in ex:
        assert -1.95 <= h <= 1.95  # suma maxima de amplitudes = 1.92


def test_pure_component_extremes_at_expected_times():
    c = (Constituent("M2", 12.0, 1.0),)
    # El maximo en t=0 es borde de ventana y no se reporta.
    ex = find_extremes(0.0, 24.0, constituents=c)
    assert [k for _, k, _ in ex] == ["bajamar", "pleamar", "bajamar"]
    assert [t for t, _, _ in ex] == pytest.approx([6.0, 12.0, 18.0], abs=1e-3)


def test_current_zero_at_extremum_and_signed_elsewhere():
    c = (Constituent("M2", 12.0, 1.0),)
    assert current_at(0.0, c) == pytest.approx(0.0, abs=1e-6)
    assert current_at(3.0, c) < 0  # bajando de pleamar a bajamar


def test_hourly_series_length_and_values():
    s = hourly_series(2.0, 5)
    assert [t for t, _ in s] == [2.0, 3.0, 4.0, 5.0, 6.0]
    assert s[0][1] == pytest.approx(height_at(2.0))


def test_render_ascii_contains_bars_and_values():
    out = render_ascii([(0.0, 1.0), (1.0, -1.0)], width=10)
    assert "#" in out and "+1.000 m" in out and "-1.000 m" in out
    with pytest.raises(ValueError):
        hourly_series(0.0, 0)
    with pytest.raises(ValueError):
        render_ascii([(0.0, 0.0)], width=1)
    assert render_ascii([]) == "(sin datos)"


def test_default_components_periods():
    assert {c.name: c.period_hours for c in DEFAULT_CONSTITUENTS} == {
        "M2": 12.4206012, "S2": 12.0, "K1": 23.93447213, "O1": 25.81933871}
