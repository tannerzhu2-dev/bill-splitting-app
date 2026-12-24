from fractions import Fraction

import pytest

from app.app_algorithm import Person, Split_Check

Anna = Person(1, Fraction(1, 8))
Benjamin = Person(2, Fraction(1, 5))
Tax_rate = Fraction(1, 10)

def test_split_check_init_good():
    bill = Split_Check(Tax_rate, [Anna, Benjamin], 1000, 1)
    assert bill.subtotal == 1000
    assert bill.host_id == 1


def test_split_check_init_edge():
    bill = Split_Check(Tax_rate, [Anna, Benjamin], 0, 1)
    assert bill.subtotal == 0

@pytest.mark.parametrize("subtotal, host_id", [
    (-1, 1),       # negative subtotal
    (1000, 99),    # host isn't a guest
])
def test_split_check_init_bad(subtotal, host_id):
    with pytest.raises(ValueError):
        Split_Check(Tax_rate, [Anna, Benjamin], subtotal, host_id)


def test_split_check_split_method_good():
    bill = Split_Check(Tax_rate, [Anna, Benjamin], 1000, 1)
    assert bill.split_method() == {1: 550, 2: 550}

def test_split_check_split_method_edge():
    bill = Split_Check(Tax_rate, [Anna, Benjamin], 1001, 2)
    assert bill.split_method() == {1: 550, 2: 551}


