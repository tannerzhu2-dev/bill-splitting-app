from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)



def test_split_check_evenly_endpoint_good():
    body = {
        "tax_rate": 10,        
        "subtotal": 3000,      
        "host_id": 1,
        "guest_list": [
            {"person_id": 1, "tip_percentage": 20},
            {"person_id": 2, "tip_percentage": 0},
            {"person_id": 3, "tip_percentage": 0},
        ],
    }
    response = client.post("/split/check/evenly", json=body)
    assert response.status_code == 200
    result = response.json()
    assert len(result) == 3
    owed = {person["person_id"]: person["total_owed"] for person in result}
    assert owed == {1: 1320, 2: 1100, 3: 1100}   # 1100 + 20% = 1320




def test_split_check_evenly_endpoint_bad():
    body = {
        "tax_rate": 10,        
        "subtotal": 3000,      
        "host_id": 9,
        "guest_list": [
            {"person_id": 1, "tip_percentage": 0},
            {"person_id": 2, "tip_percentage": 0},
            {"person_id": 3, "tip_percentage": 0},
        ],
    }    
    response = client.post("/split/check/evenly", json=body)
    assert response.status_code == 400