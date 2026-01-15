def test_tasks_crud_and_404(client):
    # list empty
    r = client.get("/api/tasks")
    assert r.status_code == 200
    assert r.json() == []

    # create
    r = client.post("/api/tasks", json={"title": "T1", "description": "D", "completed": False})
    assert r.status_code == 201
    created = r.json()
    assert created["id"] == 1
    assert created["title"] == "T1"

    # get
    r = client.get("/api/tasks/1")
    assert r.status_code == 200
    assert r.json()["title"] == "T1"

    # update
    r = client.put("/api/tasks/1", json={"completed": True, "title": "T1b"})
    assert r.status_code == 200
    assert r.json()["completed"] is True
    assert r.json()["title"] == "T1b"

    # delete
    r = client.delete("/api/tasks/1")
    assert r.status_code == 204

    # get 404
    r = client.get("/api/tasks/1")
    assert r.status_code == 404

    # update 404
    r = client.put("/api/tasks/999", json={"title": "x"})
    assert r.status_code == 404

    # delete 404
    r = client.delete("/api/tasks/999")
    assert r.status_code == 404
