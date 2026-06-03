"""Tests for the /projects routes."""


def test_create_project(client, make_project):
    project = make_project("My Song")
    assert project["name"] == "My Song"
    assert project["id"] is not None


def test_list_projects_empty(client):
    assert client.get("/projects").json() == []


def test_get_project_by_id(client, make_project):
    project = make_project("Album")
    resp = client.get(f"/projects/id/{project['id']}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Album"


def test_get_project_by_id_not_found(client):
    resp = client.get("/projects/id/999")
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Project not found"


def test_get_project_by_name(client, make_project):
    make_project("Demo")
    resp = client.get("/projects/name/Demo")
    assert resp.status_code == 200
    assert resp.json()["name"] == "Demo"


def test_get_project_by_name_not_found(client):
    resp = client.get("/projects/name/Nope")
    assert resp.status_code == 404


def test_update_project_name(client, make_project):
    project = make_project("Old Name")
    resp = client.patch(f"/projects/id/{project['id']}/new/New Name")
    assert resp.status_code == 200

    updated = client.get(f"/projects/id/{project['id']}").json()
    assert updated["name"] == "New Name"


def test_delete_project(client, make_project, make_track):
    project = make_project("Throwaway")
    make_track(project["id"], "T")  # exercises the track-cascade branch of delete
    resp = client.delete(f"/projects/id/{project['id']}")
    assert resp.status_code == 200
    assert client.get(f"/projects/id/{project['id']}").status_code == 404