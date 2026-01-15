def test_register_ok_and_duplicate(client):
    r = client.post(
        "/api/auth/register",
        json={"username": "alice", "email": "alice@example.com", "password": "secret123"},
    )
    assert r.status_code == 201
    assert r.json()["username"] == "alice"

    r = client.post(
        "/api/auth/register",
        json={"username": "alice", "email": "alice2@example.com", "password": "secret123"},
    )
    assert r.status_code == 400


def test_login_ok_and_me_ok(client):
    client.post(
        "/api/auth/register",
        json={"username": "bob", "email": "bob@example.com", "password": "secret123"},
    )

    r = client.post(
        "/api/auth/login",
        data={"username": "bob", "password": "secret123"},
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200
    token = r.json()["access_token"]

    r = client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["username"] == "bob"


def test_login_fail_401(client):
    client.post(
        "/api/auth/register",
        json={"username": "carol", "email": "carol@example.com", "password": "secret123"},
    )

    r = client.post(
        "/api/auth/login",
        data={"username": "carol", "password": "wrong"},
        headers={"content-type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 401


def test_me_without_token_401(client):
    r = client.get("/api/users/me")
    assert r.status_code == 401
