import pytest
from fw_interfaces.msg import Energy
from fw_power.policy import ceiling


def evaluate(wh, age=0, solar=0.0):
    reading = Energy(boot_ms=100, valid=True, remaining_wh=wh, solar_w=solar)
    return ceiling(reading, 100 + age, capacity_wh=1000.0, reserve_wh=300.0,
                   batch_wh=100.0, study_wh=400.0)


@pytest.mark.parametrize("wh,expected", [(0., 0), (300., 0), (301., 1),
                                         (400., 2), (700., 3), (1001., 0)])
def test_boundaries(wh, expected):
    assert evaluate(wh).level == expected


def test_bad_readings_and_no_weather_credit():
    assert evaluate(900., age=-1).level == 0
    assert evaluate(900., age=6001).level == 0
    assert evaluate(900., solar=float("nan")).level == 0
    assert evaluate(301., solar=9999.).level == 1
