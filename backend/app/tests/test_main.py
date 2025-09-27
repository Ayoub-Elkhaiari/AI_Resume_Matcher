from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "status" in response.json()

def test_screen_resume_file_missing():
    response = client.post("/screen", data={"job_description": "Python developer"})
    assert response.status_code == 400
    assert response.json()["detail"] == "file missing"

def test_screen_resume_job_empty():
    from io import BytesIO
    file = BytesIO(b"Dummy content")
    file.name = "dummy.pdf"
    response = client.post("/screen", files={"file": (file.name, file, "application/pdf")}, data={"job_description": ""})
    assert response.status_code == 400
    assert response.json()["detail"] == "job_description empty"
