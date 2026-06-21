import pytest
from timer import TimeCore

@pytest.fixture
def core():
    return TimeCore()

@pytest.mark.parametrize("mins, secs, expected_total", [
    (0, 0, 0),
    (0, 59, 59),
    (1, 0, 60),
    (0, 90, 90),
    (1, 90, 150),
    (1440, 0, 86400),
])
def test_to_total_seconds_diverse_cases(core, mins, secs, expected_total):
    assert core.to_total_seconds(mins, secs) == expected_total

@pytest.mark.parametrize("total_seconds, expected_string", [
    (0, "00:00"),
    (59, "00:59"),
    (60, "01:00"),
    (61, "01:01"),
    (3599, "59:59"),
    (3600, "60:00"),
    (7205, "120:05"),
])
def test_format_time_transitions(core, total_seconds, expected_string):
    assert core.format_time(total_seconds) == expected_string

def test_negative_edge_cases(core):
    with pytest.raises(ValueError):
        core.to_total_seconds(-1, 0)
    with pytest.raises(ValueError):
        core.to_total_seconds(0, -1)
    with pytest.raises(ValueError):
        core.to_total_seconds(-999, -999)
