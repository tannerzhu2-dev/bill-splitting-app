from decimal import Decimal
from fractions import Fraction

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.app_algorithm import Claim, Item, Itemized_Bill, Person, Split_Check

app = FastAPI(title="Bill Splitting API")


#@app.get("/health") line registers the health function on that object (app)
@app.get("/health")                           # @app.get() is a decorator
                                              # whenever a GET request is sent to /health
                                              # the function below is ran
def health(): 
    return {"status" : "ok"}



#BaseModel forces the request must look like this

class PersonInput(BaseModel):
    person_id: int
    tip_percentage: Decimal

class ItemInput(BaseModel):
    item_id: int
    price_cents: int 

class ClaimInput(BaseModel):
    item_id: int
    person_id: int
    claimed_at: int


class Split_Check_Evenly_Input(BaseModel):
    tax_rate: Decimal
    guest_list: list[PersonInput]
    subtotal: int
    host_id: int


class Itemized_Bill_Input(BaseModel):
    tax_rate: Decimal
    guest_list: list[PersonInput]
    item_list: list[ItemInput]
    claims_list: list[ClaimInput]


@app.post("/split/check/evenly")
def split_check_evenly(data: Split_Check_Evenly_Input):
    guests: list[Person] = []
    for g in data.guest_list:
        guests.append(Person(g.person_id, Fraction(g.tip_percentage) / 100))
    try:
        bill = Split_Check(Fraction(data.tax_rate) / 100, guests, data.subtotal, data.host_id)
        return bill.calculate()
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))


@app.post("/itemized/bill")
def itemized_bill(data: Itemized_Bill_Input):
    guests: list[Person] = []
    items: list[Item] = []
    claims: list[Claim] = []

    for g in data.guest_list:
        guests.append(Person(g.person_id, Fraction(g.tip_percentage) / 100))

    for i in data.item_list:
        items.append(Item(i.item_id, i.price_cents))

    for c in data.claims_list:
        claims.append(Claim(c.item_id, c.person_id, c.claimed_at))

    try:
        bill = Itemized_Bill(Fraction(data.tax_rate) / 100, guests, items, claims)
        return bill.calculate()
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))



    
