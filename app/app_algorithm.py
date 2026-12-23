from dataclasses import dataclass
# abc forces child class to implement specific methods
from abc import ABC, abstractmethod
from fractions import Fraction
from math import floor

"""
Mental Note:

   - 1. Subtotal
   - 2. Tax on the bill = Subtotal * tax rate
   - 3. Tip = (Subtotal + tax on the bill) * tip percentage
   - 4. Final Bill = Subtotal + Tax on the bill + Tip


   MISC
   - Integer cent method
       - 100 = $1
       - 250 = $2.50
       - 3353 = $33.53
   - We created custom round function to deal with $0.004
      - Rule: round up for 0.005 cent
              round down for 0.002 cent


"""



#dataclass auto write boilerplate methods (init, eq, repr)
# why: writing a standard class requires repeating variable names multiple times and manually coding basic behaviors
#frozen=True: Make the class READ-ONLY
@dataclass(frozen=True)
class Person:
    person_id: int
    tip_percentage: Fraction

@dataclass(frozen=True)
class Item:
    item_id: int
    price_cents: int

@dataclass(frozen=True)
class Claim:
    item_id: int
    person_id: int
    # since phone have different clocks, it more accurate
    # to have the database's autho-increment assign the claimID
    claimed_at: int

@dataclass(frozen=True)
class PersonResult:
    person_id: int
    amount_before_tip: int
    tip: int
    total_owed:int



# Makes base class (Bill) enforce abstract methods
class Bill(ABC):
    def __init__(self, tax_rate: Fraction, guest_list: list[Person]):
        if tax_rate < 0:
            raise ValueError(f"tax_rate can't be negative: {tax_rate}")
        if not guest_list:
            raise ValueError("Need at least one guest")

        person_ids = [guest.person_id for guest in guest_list]
        if len(person_ids) != len(set(person_ids)):
            raise ValueError("Duplicate person_id in guest_list")

        for guest in guest_list:
            if guest.tip_percentage < 0:
                raise ValueError(f"Negative tip for person {guest.person_id}")

        self.tax_rate = tax_rate
        self.subtotal = 0
        self.guest_list = guest_list


    # formula: subtotal * tax_rate = tax on the bill
    # used when: once subtotal has been finalized
    # return: in cents
    def calculate_tax(self) -> int:
        return self.round_cents((self.subtotal * self.tax_rate))


    # formula: subtotal + tax on the bill = bill before tip
    # used when: to add tax to the bill
    # return: in cents
    def bill_with_tax(self) -> int:
        return (self.subtotal + self.calculate_tax())




    # we need abstract method since we have two modes
    # split evenly OR itemized bill
    @abstractmethod
    def split_method(self) -> dict[int, int]:
        """return {person_id: cents owed before tip}"""


    def verify_split(self, shares: dict[int, int]) -> None:
        expected: int = self.bill_with_tax()
        actual: int = sum(shares.values())
        if (actual != expected):
            raise ValueError(f"Values do not add up. "
                             f"Actual amount = {actual}, expected amount = {expected}")



    def calculate(self) -> list[PersonResult]:
        shares: dict[int, int] = self.split_method()
        self.verify_split(shares)
        results = []
        for guest in self.guest_list:
            if guest.person_id not in shares:
                raise ValueError(f"No shares for person {guest.person_id}")
            amount: int = shares[guest.person_id]
            tip = self.calculate_tip(amount, guest.tip_percentage)
            results.append(PersonResult(guest.person_id, amount, tip, amount + tip))
        return results


    # formula: person's share * tip percentage
    # used when: to add tip on top of the bill 
    # return: in cents
    @staticmethod
    def calculate_tip(amount_before_tip: int, tip_percentage: Fraction) -> int:
        return Bill.round_cents((amount_before_tip * tip_percentage))


    # @staticmethod don't need data from self
    # benefit: no wasted memory (don't need to create object to call method) 
    # accidentally modify an instance variable
    @staticmethod
    def round_cents(value: Fraction) -> int:
        return floor(value + Fraction(1,2))

    

class Split_Check(Bill):
    def __init__(self, tax_rate: Fraction, guest_list: list[Person], subtotal: int, host_id: int):
        super().__init__(tax_rate, guest_list)

        if subtotal < 0:
            raise ValueError(f"subtotal can't be negative: {subtotal}")
        if host_id not in {guest.person_id for guest in guest_list}:
            raise ValueError(f"host_id {host_id} is not in the guest list")


        self.subtotal = subtotal
        self.host_id = host_id


    def split_method(self) -> dict[int, int]:
        total_with_tax:int = self.bill_with_tax()
        shares_per_person: int = total_with_tax // len(self.guest_list)
        leftover_cent: int = total_with_tax % len(self.guest_list)
        shares = {}
        for guest in self.guest_list:
            shares[guest.person_id] = shares_per_person
        shares[self.host_id] += leftover_cent
        return shares


class Itemized_Bill(Bill):
    def __init__(self, tax_rate: Fraction, guest_list: list[Person], item_list: list[Item], claims_list: list[Claim]):
        super().__init__(tax_rate, guest_list)

        if not item_list:
            raise ValueError("Need at least one item")

        item_ids = {food.item_id for food in item_list}
        if len(item_ids) != len(item_list):
            raise ValueError("Duplicate item_id in item_list")

        for food in item_list:
            if food.price_cents < 0:
                raise ValueError(f"Item {food.item_id} has a negative price")

        subtotal = sum(food.price_cents for food in item_list)
        if subtotal <= 0:
            raise ValueError("Item prices must add up to more than 0")

        person_ids = {guest.person_id for guest in guest_list}
        seen_pairs: set[tuple[int, int]] = set()
        for claim in claims_list:
            if claim.item_id not in item_ids:
                raise ValueError(f"Claim for unknown item {claim.item_id}")
            if claim.person_id not in person_ids:
                raise ValueError(f"Claim by unknown person {claim.person_id}")
            pair = (claim.item_id, claim.person_id)
            if pair in seen_pairs:
                raise ValueError(
                    f"Person {claim.person_id} claimed item {claim.item_id} twice")
            seen_pairs.add(pair)

        claimed_ids = {claim.item_id for claim in claims_list}
        for food in item_list:
            if food.item_id not in claimed_ids:
                raise ValueError(f"Item {food.item_id} has no claims")

        self.item_list = item_list
        self.claims_list = claims_list
        self.subtotal = sum(item.price_cents for item in item_list)
        # same as this
        #for item in item_list:
        #    self.subtotal += item.price_cents



    def split_method(self) -> dict[int, int]:
        claimed_by: dict[int, list[int]] = {}
        latest_claim: dict[int, int] = {g.person_id: 0 for g in self.guest_list}
        for claim in self.claims_list:
            claimed_by.setdefault(claim.item_id, []).append(claim.person_id)
            latest_claim[claim.person_id] = max(latest_claim[claim.person_id], claim.claimed_at)

        # step 1: store it by item_id, int[person_id]
        # set and initized shares_per_person's key(person_id) = 0
        shares_per_person: dict[int, Fraction] = {g.person_id: Fraction(0) for g in self.guest_list}


        # step 2: store the subtotal to each (temp) guest with thier subtotal dict[int, subtotal]
        for food in self.item_list:
            # we are grabbing the list of people who shared this item
            # each varible exist to split it evenly
            sharers = claimed_by[food.item_id]
            each = Fraction(food.price_cents, len(sharers))
            for pid in sharers:
                shares_per_person[pid] += each


        # step 3: add tax for that person's bill 
        # Note: (person's bill * tax rate) to add
        #       tax on the bill isn't valid since
        #       it introduce extra cents
        food_total: int = self.subtotal
        total_with_tax: int = self.bill_with_tax()
        remainder: dict[int, Fraction] = {}
        floored_share: dict[int, int] = {}
        leftover_cent: int = 0
        for pid, foodcost in shares_per_person.items():
            exact_shares: Fraction
            exact_shares = (foodcost * total_with_tax) / food_total
            floored_share[pid] = floor(exact_shares)
            remainder[pid] = exact_shares - floored_share[pid]


        # step 4: hand out leftover cents (largest remainder, then latest claim, then lowest id)
        leftover_cent = total_with_tax - sum(floored_share.values())


        # order for handing out leftover cents
        # 1. Biggest remainder
        # 2. Last person to claim on the overall bill
        # 3. Lowest person_id
        ordered = sorted(remainder, key=lambda pid: (remainder[pid], latest_claim[pid], -pid),reverse=True)
        for i in range(leftover_cent):
            floored_share[ordered[i]] += 1
        return floored_share





        



