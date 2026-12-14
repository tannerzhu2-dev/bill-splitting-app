from fastapi.testclient import TestClient

from app.main import app

# uses httpx internally but doesn't install it for you (why requirement.txt has httpx)
# TestClient from FastAPI building a request, delivering it to the app, and reading the response
client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200                     # 200 == success 
    assert response.json() == {"status" : "never"}