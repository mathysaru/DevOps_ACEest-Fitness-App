# tests/test_api.py
import os, json, tempfile
import pytest
from app.aceest_api import app, DATA_FILE, save_data

@pytest.fixture
def client(tmp_path, monkeypatch):
    # redirect data file to a temp file per test
    tmpfile = tmp_path / "data.json"
    monkeypatch.setenv("DATA_FILE", str(tmpfile))  # not directly used but safe
    # ensure module uses /tmp/aceest_data.json by default - we will override save/load functions
    def temp_save(d):
        with open(str(tmpfile), "w") as f:
            json.dump(d, f)
    def temp_load():
        if tmpfile.exists():
            with open(str(tmpfile), "r") as f:
                return json.load(f)
        return {"users": {}, "workouts": []}
    # monkeypatch functions
    import app.aceest_api as api
    api.save_data = temp_save
    api.load_data = temp_load

    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_home(client):
    r = client.get('/')
    assert r.status_code == 200
    assert b"ACEest" in r.data or b"API" in r.data

def test_user_and_bmi_bmr(client):
    r = client.post('/user', json={"name":"Test","regn_id":"R1","age":30,"gender":"M","height_cm":175,"weight_kg":70})
    assert r.status_code == 200
    # bmi
    r2 = client.post('/bmi', json={"weight_kg":70,"height_cm":175})
    assert r2.status_code == 200
    assert "bmi" in r2.get_json()
    # bmr
    r3 = client.post('/bmr', json={"gender":"M","weight_kg":70,"height_cm":175,"age":30})
    assert r3.status_code == 200
    assert "bmr" in r3.get_json()

def test_log_and_list_workout(client):
    payload = {"regn_id":"R1","category":"Workout","exercise":"Pushup","duration_min":10}
    r = client.post('/workouts', json=payload)
    assert r.status_code == 201
    R = client.get('/workouts')
    assert R.status_code == 200
    data = R.get_json()
    assert isinstance(data, list)
    assert len(data) == 1
