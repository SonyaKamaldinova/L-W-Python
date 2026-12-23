from fastapi.testclient import TestClient

from app import create_app


def booking(booking_id="b1", room="A", start=10, end=12):
    return {"id": booking_id, "room": room, "start": start, "end": end}


def test_initial_state(client):
    response = client.get("/state")
    assert response.status_code == 200
    assert response.json() == {"active_ids": []}


def test_default_config():
    with TestClient(create_app()) as client:
        response = client.get("/state")
        assert response.status_code == 200
        assert response.json() == {"active_ids": []}


def test_app_config_environment(config_file, monkeypatch):
    monkeypatch.setenv("APP_CONFIG", str(config_file))
    with TestClient(create_app()) as client:
        response = client.get("/state")
        assert response.status_code == 200
        assert response.json() == {"active_ids": []}


def test_create_booking(client):
    response = client.post("/bookings", json=booking())
    assert response.status_code == 201
    assert response.json() == {"id": "b1"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


def test_cancel_booking(client):
    client.post("/bookings", json=booking())
    response = client.delete("/bookings/b1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/state").json() == {"active_ids": []}


def test_unknown_room(client):
    response = client.post("/bookings", json=booking(room="C"))
    assert response.status_code == 404
    assert response.json() == {"detail": "unknown_room"}
    assert client.get("/state").json() == {"active_ids": []}


def test_invalid_interval(client):
    response = client.post("/bookings", json=booking(start=12, end=10))
    assert response.status_code == 422
    assert response.json() == {"detail": "invalid_interval"}
    assert client.get("/state").json() == {"active_ids": []}


def test_overlap(client):
    client.post("/bookings", json=booking())
    response = client.post("/bookings", json=booking(booking_id="b2", start=11, end=13))
    assert response.status_code == 409
    assert response.json() == {"detail": "overlap"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


def test_duplicate_id(client):
    client.post("/bookings", json=booking())
    response = client.post("/bookings",
                           json=booking(booking_id="b1",
                                        room="C",
                                        start=12,
                                        end=10))
    assert response.status_code == 409
    assert response.json() == {"detail": "duplicate_id"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}


def test_unknown_room_before_invalid_interval(client):
    response = client.post("/bookings", json=booking(room="C", start=12, end=10))
    assert response.status_code == 404
    assert response.json() == {"detail": "unknown_room"}


def test_cancel_not_active(client):
    response = client.delete("/bookings/missing")
    assert response.status_code == 404
    assert response.json() == {"detail": "not_active"}
    assert client.get("/state").json() == {"active_ids": []}


def test_rejected_id_remains_available(client):
    rejected = client.post("/bookings",
                           json=booking(booking_id="reusable",
                                        start=12,
                                        end=12))
    assert rejected.status_code == 422
    accepted = client.post("/bookings", json=booking(booking_id="reusable"))
    assert accepted.status_code == 201


def test_id_reserved_after_cancellation(client):
    client.post("/bookings", json=booking())
    client.delete("/bookings/b1")
    response = client.post("/bookings", json=booking(booking_id="b1", start=14, end=15))
    assert response.status_code == 409
    assert response.json() == {"detail": "duplicate_id"}


def test_missing_required_field(client):
    response = client.post("/bookings", json={"id": "b1", "room": "A", "start": 10})
    assert response.status_code == 422
    body = response.json()
    assert isinstance(body["detail"], list)
    assert body["detail"][0]["type"] == "missing"


def test_malformed_json(client):
    response = client.post("/bookings",
                           content='{"id":"b1","room":',
                           headers={"Content-Type": "application/json"})
    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)


def test_state_ids_are_sorted(client):
    for booking_id, start in (("z", 1), ("a", 3), ("m", 5)):
        response = client.post("/bookings",
                               json=booking(booking_id=booking_id,
                                            start=start,
                                            end=start + 1))
        assert response.status_code == 201

    assert client.get("/state").json() == {"active_ids": ["a", "m", "z"]}


def test_control_scenario(client):
    response = client.post("/bookings", json=booking())
    assert response.status_code == 201
    response = client.post("/bookings", json=booking(booking_id="b2", start=11, end=12))
    assert response.status_code == 409
    assert response.json() == {"detail": "overlap"}
    assert client.get("/state").json() == {"active_ids": ["b1"]}
    response = client.post("/bookings", json=booking(booking_id="b3", start=12, end=13))
    assert response.status_code == 201
    response = client.post("/bookings", json=booking(booking_id="b4", room="B"))
    assert response.status_code == 201
    assert client.get("/state").json() == {"active_ids": ["b1", "b3", "b4"]}
    response = client.delete("/bookings/b1")
    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/state").json() == {"active_ids": ["b3", "b4"]}
    response = client.post("/bookings", json=booking(booking_id="b5"))
    assert response.status_code == 201
    assert client.get("/state").json() == {"active_ids": ["b3", "b4", "b5"]}