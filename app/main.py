from decimal import Decimal
from fractions import Fraction

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.app_algorithm import Person, Split_Check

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


class Split_Check_Evenly_Input(BaseModel):
    tax_rate: Decimal
    guest_list: list[PersonInput]
    subtotal: int
    host_id: int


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