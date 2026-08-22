import pytest
from datetime import datetime

from ledgerline.reporting.periods import month_period


def test_february_2024_excludes_march_1():
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 1)), "February period should not include March 1"


def test_february_2024_excludes_march_2():
    period = month_period(2024, 2)
    assert not period.contains(datetime(2024, 3, 2)), "February period should not include March 2"


def test_march_2024_includes_march_1():
    period = month_period(2024, 3)
    assert period.contains(datetime(2024, 3, 1)), "March period should include March 1"


def test_april_2024_excludes_may_1():
    period = month_period(2024, 4)
    assert not period.contains(datetime(2024, 5, 1)), "April period should not include May 1"


def test_january_2024_excludes_february_1():
    period = month_period(2024, 1)
    assert not period.contains(datetime(2024, 2, 1)), "January period should not include February 1"
