"""Tests for the /clips routes and playback control.

Clips and playback are tested against fakes so no microphone or audio device is
touched. These tests cover the *router* logic: project/track validation and
delegation to the repo/controller.
"""


def test_record_new_clip_starts_recording(client, make_project, make_track, fake_recording):
    project = make_project("P")
    track = make_track(project["id"], "T")
    resp = client.post(
        f"/projects/id/{project['id']}/tracks/id/{track['id']}/record_new_clip"
    )
    assert resp.status_code == 200
    assert fake_recording.started == [(project["id"], track["id"])]


def test_record_new_clip_invalid_combination(client, make_project, make_track, fake_recording):
    project_a = make_project("A")
    project_b = make_project("B")
    track = make_track(project_a["id"], "T")  # belongs to A

    resp = client.post(
        f"/projects/id/{project_b['id']}/tracks/id/{track['id']}/record_new_clip"
    )
    assert resp.status_code == 404
    assert resp.json()["detail"] == "Project/Track combination is invalid"
    assert fake_recording.started == []  # never started


def test_stop_recording(client, fake_recording):
    resp = client.post("/record_new_clip/stop")
    assert resp.status_code == 200
    assert fake_recording.stopped == 1


def test_list_clips_from_track(client, make_project, make_track, fake_clip_repo):
    project = make_project("P")
    track = make_track(project["id"], "T")
    fake_clip_repo.seed(track["id"])
    fake_clip_repo.seed(track["id"])

    resp = client.get(f"/tracks/id/{track['id']}/clips")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_clip_by_id_not_found(client, fake_clip_repo):
    resp = client.get("/clips/id/999")
    assert resp.status_code == 404


def test_play_and_stop_clip(client, make_project, make_track, fake_clip_repo, fake_playback):
    project = make_project("P")
    track = make_track(project["id"], "T")
    clip = fake_clip_repo.seed(track["id"])

    play = client.post(
        f"/projects/id/{project['id']}/tracks/id/{track['id']}/clips/id/{clip.id}"
    )
    assert play.status_code == 200
    assert fake_playback.played == [(project["name"], track["name"], clip.id)]

    stop = client.post("/clips/stop")
    assert stop.status_code == 200
    assert fake_playback.stopped == 1


def test_delete_clip(client, make_project, make_track, fake_clip_repo):
    project = make_project("P")
    track = make_track(project["id"], "T")
    clip = fake_clip_repo.seed(track["id"])

    resp = client.delete(
        f"/projects/id/{project['id']}/tracks/id/{track['id']}/clips/id/{clip.id}"
    )
    assert resp.status_code == 200
    assert fake_clip_repo.get_clip_by_id(clip.id, None) is None