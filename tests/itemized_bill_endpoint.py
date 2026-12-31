from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

def test_itemized_bill_good():
    body = {
    "tax_rate": 10,
    "guest_list": [
        {
        "person_id": 1,
        "tip_percentage": 8
        },
        {
        "person_id": 2,
        "tip_percentage": 10
        },
        {
        "person_id": 3,
        "tip_percentage": 0
        }
    ],
    "item_list": [
        {
        "item_id": 1,
        "price_cents": 3500
        },
        {
        "item_id": 2,
        "price_cents": 500
        },
        {
        "item_id": 3,
        "price_cents": 1500
        }
    ],
    "claims_list": [
        {
        "item_id": 1,
        "person_id": 1,
        "claimed_at": 1
        },
        {
        "item_id": 1,
        "person_id": 2,
        "claimed_at": 1
        },
        {
        "item_id": 1,
        "person_id": 3,
        "claimed_at": 1
        },
        {
        "item_id": 2,
        "person_id": 2,
        "claimed_at": 1
        },
        {
        "item_id": 3,
        "person_id": 3,
        "claimed_at": 1
        }
    ]
    }

    response = client.post("/itemized/bill", json=body)
    assert response.status_code == 200
    result = response.json()
    assert len(result) == 3
    owed = {person["person_id"]: person["total_owed"] for person in result}
    assert owed == {1: 1387, 2: 2016, 3: 2933}


def test_itemized_bill_bad():
    body = {
        "tax_rate": 10,
        "guest_list": [
            {
            "person_id": 1,
            "tip_percentage": 8
            },
            {
            "person_id": 2,
            "tip_percentage": 10
            },
            {
            "person_id": 3,
            "tip_percentage": 0
            }
        ],
        "item_list": [
            {
            "item_id": 1,
            "price_cents": 3500
            },
            {
            "item_id": 2,
            "price_cents": 500
            },
            {
            "item_id": 3,
            "price_cents": 1500
            }
        ],
        "claims_list": [
            {
            "item_id": 1,
            "person_id": 1,
            "claimed_at": 1
            },
            {
            "item_id": 1,
            "person_id": 2,
            "claimed_at": 1
            },
            {
            "item_id": 1,
            "person_id": 3,
            "claimed_at": 1
            },
            {
            "item_id": 2,
            "person_id": 2,
            "claimed_at": 1
            },
            {
            "item_id": 3,
            "person_id": 9,
            "claimed_at": 1
            }
        ]
        }
    response = client.post("/itemized/bill", json=body)
    assert response.status_code == 400
    assert "unknown person" in response.json()["detail"]
    
