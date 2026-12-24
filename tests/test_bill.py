from fractions import Fraction

import pytest

from app.app_algorithm import Bill, Person


class FakeBill(Bill):
    def __init__(self, tax_rate: Fraction, guest_list: list, subtotal: int=0, shares: dict| None = None):
        super().__init__(tax_rate, guest_list)
        self.subtotal = subtotal
        self.shares = shares or {}

    def split_method(self):
        return self.shares


def test_round_cents_good():
    assert Bill.round_cents(Fraction(11, 4)) == 3


def test_round_cents_edge():
    assert Bill.round_cents(Fraction(5, 2)) == 3
    assert Bill.round_cents(Fraction(12, 5)) == 2


def test_round_cents_bad():
    with pytest.raises(TypeError):
        Bill.round_cents("2.5")


def test_calculate_tip_good():
    assert Bill.calculate_tip(1000, Fraction(1, 5)) == 200


def test_calculate_tip_edge():
    assert Bill.calculate_tip(100, Fraction(1, 8)) == 13
    assert Bill.calculate_tip(100, Fraction(0)) == 0


def test_calculate_tip_bad():
    with pytest.raises(TypeError):
        Bill.calculate_tip(100, None)



Anna = Person(1, Fraction(1, 8))
Benjamin = Person(2, Fraction(1, 5))
Tax_rate = Fraction(1, 10)

def test_init_good():
    bill = FakeBill(Tax_rate, [Anna, Benjamin])
    assert bill.tax_rate == Tax_rate
    assert bill.guest_list == [Anna, Benjamin]


def test_init_edge():
    bill = FakeBill(Fraction(0), [Benjamin])
    assert bill.tax_rate == 0


@pytest.mark.parametrize("tax_rate, guests", [
    (Fraction(-1, 10), [Anna]),                  # negative tax
    (Tax_rate, []),                              # no guests
    (Tax_rate, [Anna, Anna]),                    # duplicate person_id
    (Tax_rate, [Person(3, Fraction(-1, 5))]),    # negative tip
])
def test_init_bad(tax_rate, guests):
    with pytest.raises(ValueError):
        FakeBill(tax_rate, guests)


# since bill_with_tax is closely related to calculate_tax
# we will create test to cover both 
def test_tax_good():
    Bill = FakeBill(Tax_rate, [Anna, Benjamin], 1000)
    subtotal = Bill.bill_with_tax()
    tax = Bill.calculate_tax()
    assert subtotal == 1100
    assert tax == 100


def test_tax_edge():
    Bill = FakeBill(Tax_rate, [Anna, Benjamin], 1005)
    subtotal = Bill.bill_with_tax()
    tax = Bill.calculate_tax()
    assert subtotal == 1106
    assert tax == 101


def test_verify_split_good():
    bill = FakeBill(Tax_rate, [Anna, Benjamin], subtotal=1000)
    bill.verify_split({1: 600, 2: 500})          


def test_verify_split_edge():
    bill = FakeBill(Tax_rate, [Anna])            
    bill.verify_split({1: 0})


def test_verify_split_bad():
    bill = FakeBill(Tax_rate, [Anna, Benjamin], subtotal=1000)
    with pytest.raises(ValueError):
        bill.verify_split({1: 600, 2: 499})      



def test_calculate_good():
    bill = FakeBill(Tax_rate, [Anna, Benjamin], subtotal=1000, shares={1: 600, 2: 500})
    total = {}
    for r in bill.calculate():
        total[r.person_id] = r.total_owed
    assert total == {1: 675, 2: 600}


def test_calculate_edge():
    bill = FakeBill(Tax_rate, [Benjamin], subtotal=1, shares={2: 1})
    assert bill.calculate()[0].total_owed == 1


def test_calculate_bad():
    bill = FakeBill(Tax_rate, [Anna, Benjamin], subtotal=1000, shares={1: 1100})
    with pytest.raises(ValueError, match="No shares"):
        bill.calculate()
    

