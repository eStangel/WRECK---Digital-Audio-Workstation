"""Tests for the /tracks routes."""
import pytest


def test_create_track(client, make_project, make_track):
    project = make_project("P")
    track = make_track(project["id"], "Vocals")
    assert track["name"] == "Vocals"
    assert track["project_id"] == project["id"]


def test_get_tracks_of_project(client, make_project, make_track):
    project = make_project("P")
    make_track(project["id"], "Drums")
    make_track(project["id"], "Bass")
    tracks = client.get(f"/projects/id/{project['id']}/tracks").json()
    assert {t["name"] for t in tracks} == {"Drums", "Bass"}


def test_get_track_by_id_not_found(client):
    resp = client.get("/tracks/id/999")
    assert resp.status_code == 404


def test_update_track_name(client, make_project, make_track):
    project = make_project("P")
    track = make_track(project["id"], "Temp")
    resp = client.patch(
        f"/projects/id/{project['id']}/tracks/id/{track['id']}/new/Lead Guitar"
    )
    assert resp.status_code == 200

    updated = client.get(f"/tracks/id/{track['id']}").json()
    assert updated["name"] == "Lead Guitar"


def test_delete_track(client, make_project, make_track):
    project = make_project("P")
    track = make_track(project["id"], "Scratch")
    resp = client.delete(f"/projects/id/{project['id']}/tracks/id/{track['id']}")
    assert resp.status_code == 200
    assert client.get(f"/tracks/id/{track['id']}").status_code == 404


@pytest.mark.xfail(
    reason="Tracks.get_track_by_name returns .all() (a list) instead of .first(); "
           "require_track then never raises. Change the impl to .first() and "
           "remove this marker."
)
def test_get_track_by_name_returns_single_track(client, make_project, make_track):
    project = make_project("P")
    make_track(project["id"], "Solo")
    resp = client.get("/tracks/name/Solo")
    assert resp.status_code == 200
    body = resp.json()
    assert isinstance(body, dict)  # currently a list -> fails
    assert body["name"] == "Solo"