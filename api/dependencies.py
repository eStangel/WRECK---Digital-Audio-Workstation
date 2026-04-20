from repositories import ProjectRepo, TrackRepo, ClipRepo, UserRepo, Projects, Tracks, Clips, Users
from audio_engine import PlaybackController, RecordingController
from functools import lru_cache


def get_project_repo() -> ProjectRepo:
    return Projects()


def get_track_repo() -> TrackRepo:
    return Tracks()


def get_clip_repo() -> ClipRepo:
    return Clips()


def get_user_repo() -> UserRepo:
    return Users()


@lru_cache
def get_playback_controller() -> PlaybackController:
    return PlaybackController()


@lru_cache
def get_recording_controller() -> RecordingController:
    print("Creating new RecordingController")
    return RecordingController(get_clip_repo())