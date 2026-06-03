import os

# security.py and session.py read these at IMPORT time and raise RuntimeError
# if they are missing. They MUST be set before `main` (or anything under it) is
# imported, so this block stays at the very top of the file.
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("DATABASE_URL", "sqlite://")  # dummy; real engine is overridden

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine
from sqlalchemy.pool import StaticPool

from main import app
from db import get_session, models
from auth import get_current_user
from api.dependencies import get_clip_repo, get_playback_controller, get_recording_controller
from repositories import ClipRepo

# Imported as modules (not names) so monkeypatch can replace the folder/recording
# helpers *where the routers look them up*.
import api.routes.project_router as project_router
import api.routes.track_router as track_router
import api.routes.clip_router as clip_router


# --------------------------------------------------------------------------- #
# Database: a fresh in-memory SQLite DB per test, fully isolated.
# StaticPool + check_same_thread=False keep the single connection alive across
# the threadpool TestClient runs sync endpoints in (otherwise the tables vanish).
# --------------------------------------------------------------------------- #
@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def _silence_filesystem(monkeypatch):
    """Replace mkdir/rmdir/rename/recording helpers with no-ops in every router.

    raising=False so a router that doesn't import a given helper is simply skipped.
    """
    noop = lambda *args, **kwargs: None
    folder_helpers = (
        "create_new_project_folder", "rename_project_folder", "delete_project_folder",
        "create_new_track_folder", "rename_track_folder", "delete_track_folder",
    )
    for module in (project_router, track_router):
        for name in folder_helpers:
            monkeypatch.setattr(module, name, noop, raising=False)
    monkeypatch.setattr(clip_router, "delete_recording", noop, raising=False)


# --------------------------------------------------------------------------- #
# Authenticated client: auth is stubbed out, DB points at SQLite, no real disk.
# Use this for project / track / clip route tests.
# --------------------------------------------------------------------------- #
@pytest.fixture(name="client")
def client_fixture(session, monkeypatch):
    _silence_filesystem(monkeypatch)

    # Routers only use get_current_user as a gate; nothing reads the user, so a
    # bare instance is enough.
    fake_user = models.User(id=1, username="tester", hashed_password="x", disabled=False)

    app.dependency_overrides[get_session] = lambda: session
    app.dependency_overrides[get_current_user] = lambda: fake_user

    yield TestClient(app)

    app.dependency_overrides.clear()


# --------------------------------------------------------------------------- #
# Unauthenticated client: only the DB is overridden, real auth is enforced.
# Use this to test the auth flow itself.
# --------------------------------------------------------------------------- #
@pytest.fixture(name="auth_client")
def auth_client_fixture(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


# --------------------------------------------------------------------------- #
# Factory fixtures: create a project / track through the API and return the
# resulting record as a dict (the POST routes return nothing, so we re-fetch).
# --------------------------------------------------------------------------- #
@pytest.fixture
def make_project(client):
    def _make(name="Test Project"):
        client.post("/projects", params={"name": name})
        projects = client.get("/projects").json()
        return next(p for p in projects if p["name"] == name)
    return _make


@pytest.fixture
def make_track(client):
    def _make(project_id, name="Test Track"):
        client.post(f"/projects/id/{project_id}/tracks/{name}")
        tracks = client.get(f"/projects/id/{project_id}/tracks").json()
        return next(t for t in tracks if t["name"] == name)
    return _make


# --------------------------------------------------------------------------- #
# Fakes for the audio boundary: clips and playback never touch a microphone or
# the filesystem. We override the dependency callables, so the lru_cache on the
# real get_playback_controller is irrelevant here.
# --------------------------------------------------------------------------- #
class FakeClipRepo(ClipRepo):
    def __init__(self):
        self.clips: dict[int, models.Clip] = {}
        self.created: list[tuple[int, int]] = []  # (project_id, track_id) pairs
        self._id = 0

    def seed(self, track_id: int) -> models.Clip:
        """Insert a clip directly, bypassing the (mocked) recording step."""
        self._id += 1
        clip = models.Clip(id=self._id, track_id=track_id, created_at=datetime.now())
        self.clips[clip.id] = clip
        return clip

    def create_clip(self, project, track, clip_created_at, session) -> None:
        self._id += 1
        clip = models.Clip(id=self._id, track_id=track.id, created_at=clip_created_at)
        self.clips[clip.id] = clip
        self.created.append((project.id, track.id))

    def get_clips_from_track(self, track_id, session):
        return [c for c in self.clips.values() if c.track_id == track_id]

    def get_clip_by_id(self, clip_id, session):
        return self.clips.get(clip_id)

    def delete_clip(self, project, track, clip, session) -> None:
        self.clips.pop(clip.id, None)


class FakePlaybackController:
    def __init__(self):
        self.played: list[tuple[str, str, int]] = []
        self.stopped = 0

    def play_clip(self, project_name, track_name, clip) -> None:
        self.played.append((project_name, track_name, clip.id))

    def stop_playback(self) -> None:
        self.stopped += 1


@pytest.fixture
def fake_clip_repo(client):
    repo = FakeClipRepo()
    app.dependency_overrides[get_clip_repo] = lambda: repo
    yield repo
    app.dependency_overrides.pop(get_clip_repo, None)


@pytest.fixture
def fake_playback(client):
    controller = FakePlaybackController()
    app.dependency_overrides[get_playback_controller] = lambda: controller
    yield controller
    app.dependency_overrides.pop(get_playback_controller, None)


class FakeRecordingController:
    def __init__(self):
        self.started: list[tuple[int, int]] = []  # (project_id, track_id)
        self.stopped = 0

    def start_recording(self, project, track) -> None:
        self.started.append((project.id, track.id))

    def stop_recording(self, session) -> None:
        self.stopped += 1


@pytest.fixture
def fake_recording(client):
    controller = FakeRecordingController()
    app.dependency_overrides[get_recording_controller] = lambda: controller
    yield controller
    app.dependency_overrides.pop(get_recording_controller, None)