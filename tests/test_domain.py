from decimal import Decimal

import pytest

from trip_splitter.domain import (
    Expense,
    allocate,
    balances,
    convert,
    settle_up,
    split_equal,
    split_exact,
    to_major,
    to_minor,
)


def test_equal_split_gives_leftover_to_payer_first():
    assert split_equal(100, ["Asha", "Ben", "Chitra"], "Ben") == {"Ben": 34, "Asha": 33, "Chitra": 33}


def test_exact_split_must_add_up():
    assert split_exact(100, {"Asha": 70, "Ben": 30}) == {"Asha": 70, "Ben": 30}
    with pytest.raises(ValueError, match="add up"):
        split_exact(100, {"Asha": 70, "Ben": 20})


def test_allocate_keeps_the_total():
    assert allocate(101, {"Asha": 1, "Ben": 1}, "Ben") == {"Asha": 50, "Ben": 51}


@pytest.mark.parametrize(
    ("amount", "currency", "minor", "text"),
    [("300.01", "INR", 30001, "300.01"), ("500", "JPY", 500, "500"), ("1.234", "KWD", 1234, "1.234")],
)
def test_minor_units_follow_the_currency(amount, currency, minor, text):
    assert to_minor(Decimal(amount), currency) == minor
    assert to_major(minor, currency) == text


def test_too_many_decimals_are_refused():
    with pytest.raises(ValueError, match="at most 0 decimals"):
        to_minor(Decimal("1.5"), "JPY")


def test_convert_rounds_half_up():
    assert convert(3000, "EUR", Decimal("105.01"), "INR") == 315030
    assert convert(1, "INR", Decimal("0.5"), "EUR") == 1


def test_settlement_clears_every_balance():
    net = balances([
        Expense("Asha", 900, {"Asha": 300, "Ben": 300, "Chitra": 300}),
        Expense("Ben", 150, {"Asha": 75, "Ben": 75}),
    ])
    assert sum(net.values()) == 0
    payments = settle_up(net)
    for payment in payments:
        net[payment.from_member] += payment.amount_minor
        net[payment.to_member] -= payment.amount_minor
    assert set(net.values()) == {0}
    assert len(payments) == 2
