from fractions import Fraction
from app.app_algorithm import Bill

def test_round_cent():
    assert Bill.round_cents(Fraction(5,2)) == 3


def 