from fractions import Fraction

import pytest

from app.app_algorithm import Claim, Item, Itemized_Bill, Person

Anna = Person(1, Fraction(1, 8))
Benjamin = Person(2, Fraction(1, 5))


Burger = Item(1, 1000)
Pizza = Item(2, 2000)
Sprite = Item(3, 499)

Claim1 = Claim(1, 1, 5)
Claim2 = Claim(2, 2, 6)
Claim3 = Claim(2, 1, 7)
Claim4 = Claim(3, 1, 10)

Tax_rate = Fraction(1, 10)


def test_itemized_Bill_init_good():
    bill = Itemized_Bill(Tax_rate, [Anna, Benjamin], [Burger, Pizza, Sprite], [Claim1, Claim2, Claim3, Claim4])
    assert bill.item_list == [Burger, Pizza, Sprite]
    assert bill.claims_list ==[Claim1, Claim2, Claim3, Claim4]
    assert bill.subtotal == 3499


def test_itemized_bill_init_edge():
    water = Item(4, 0)
    claims = [Claim(1, 1, 5), Claim(4, 1, 6)]
    bill = Itemized_Bill(Tax_rate, [Anna, Benjamin], [Burger, water], claims)
    assert bill.subtotal == 1000


@pytest.mark.parametrize("items, claims", [
    ([], []),                                          # no items
    ([Burger, Burger], [Claim1]),                      # duplicate item_id
    ([Item(1, -1)], [Claim1]),                         # negative price
    ([Item(1, 0)], [Claim1]),                          # total is 0
    ([Burger], [Claim1, Claim(9, 1, 6)]),              # unknown item
    ([Burger], [Claim(1, 99, 5)]),                     # unknown person
    ([Burger], [Claim1, Claim(1, 1, 6)]),              # claimed twice
    ([Burger, Pizza], [Claim1]),                       # pizza unclaimed
])
def test_itemized_bill_init_bad(items, claims):
    with pytest.raises(ValueError):
        Itemized_Bill(Tax_rate, [Anna, Benjamin], items, claims)


@pytest.mark.parametrize("items, claims, expected", [
    # the pizza, burger and sprite bill
    ([Burger, Pizza, Sprite], [Claim1, Claim2, Claim3, Claim4], {1: 2749, 2: 1100}),
    # each person has their own item
    ([Burger, Pizza], [Claim1, Claim2], {1: 1100, 2: 2200}),
    # one item shared evenly
    ([Pizza], [Claim2, Claim3], {1: 1100, 2: 1100}),
])
def test_itemized_bill_split_method_good(items, claims, expected):
    bill = Itemized_Bill(Tax_rate, [Anna, Benjamin], items, claims)
    assert bill.split_method() == expected


@pytest.mark.parametrize("items, claims, expected", [
    # tied leftover cent: Benjamin claimed last, so he gets it
    ([Item(1, 1001)], [Claim(1, 1, 5), Claim(1, 2, 6)], {1: 550, 2: 551}),
    # same tie, but Anna claimed last
    ([Item(1, 1001)], [Claim(1, 1, 6), Claim(1, 2, 5)], {1: 551, 2: 550}),
    # Benjamin claims nothing
    ([Burger], [Claim1], {1: 1100, 2: 0}),
    # a free item costs nothing
    ([Burger, Item(4, 0)], [Claim1, Claim(4, 2, 6)], {1: 1100, 2: 0}),
])
def test_itemized_bill_split_method_edge(items, claims, expected):
    bill = Itemized_Bill(Tax_rate, [Anna, Benjamin], items, claims)
    assert bill.split_method() == expected

def test_itemized_bill_split_method_lowest_id():
    claims = [Claim(1, 2, 5), Claim(1, 1, 5)]  # same time, Benjamin listed first
    bill = Itemized_Bill(Tax_rate, [Anna, Benjamin], [Item(1, 1001)], claims)
    assert bill.split_method() == {1: 551, 2: 550}