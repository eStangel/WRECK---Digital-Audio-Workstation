from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing_extensions import Annotated

from api.routes.project_router import require_project
from api.routes.track_router import require_track
from api.dependencies import (
    get_project_repo,
    get_track_repo,
    get_clip_repo,
    get_playback_controller,
    get_recording_controller
)
from repositories import ProjectRepo, TrackRepo, ClipRepo
from db import models, get_session
from services import delete_recording
from audio_engine import PlaybackController, RecordingController

SessionDep = Annotated[Session, Depends(get_session)]
ProjectRepoDep = Annotated[ProjectRepo, Depends(get_project_repo)]
TrackRepoDep = Annotated[TrackRepo, Depends(get_track_repo)]
ClipRepoDep = Annotated[ClipRepo, Depends(get_clip_repo)]
PlaybackControllerDep = Annotated[PlaybackController, Depends(get_playback_controller)]
RecordingControllerDep = Annotated[RecordingController, Depends(get_recording_controller)]
router = APIRouter()


@router.post("/projects/id/{project_id}/tracks/id/{track_id}/record_new_clip", tags=["Clips"])
def record_new_clip(
        project_id: int, track_id: int, session: SessionDep,
        projects: ProjectRepoDep, tracks: TrackRepoDep, recording: RecordingControllerDep):

    project, track = get_project_and_track(project_id, track_id, session, projects, tracks)

    if track.project_id == project.id:
        recording.start_recording(project, track)
    else:
        raise HTTPException(status_code=404, detail="Project/Track combination is invalid")


@router.post("/record_new_clip/stop", tags=["Clips"])
def stop_recording(session: SessionDep, recording: RecordingControllerDep):
    recording.stop_recording(session)


@router.post("/projects/id/{project_id}/tracks/id/{track_id}/clips/id/{clip_id}", tags=["Clips"])
def play_clip(project_id: int, track_id: int, clip_id: int, session: SessionDep,
              projects: ProjectRepoDep, tracks: TrackRepoDep, clips: ClipRepoDep,
              playback: PlaybackControllerDep):
    project, track = get_project_and_track(project_id, track_id, session, projects, tracks)
    clip = require_clip(
        clips.get_clip_by_id(clip_id, session)
    )
    playback.play_clip(project.name, track.name, clip)


@router.post("/clips/stop", tags=["Clips"])
def stop_clip_playback(playback: PlaybackControllerDep):
    playback.stop_playback()


@router.get("/tracks/id/{track_id}/clips", tags=["Clips"])
def get_clips_from_track(track_id: int, session: SessionDep, clips: ClipRepoDep):
    track_clips = clips.get_clips_from_track(track_id, session)
    if track_clips is None:
        raise HTTPException(status_code=404, detail="Clips not found")
    return track_clips


@router.get("/clips/id/{clip_id}", tags=["Clips"])
def get_clip_by_id(clip_id: int ,session: SessionDep, clips: ClipRepoDep):
    clip = require_clip(
        clips.get_clip_by_id(clip_id, session)
    )
    return clip


@router.delete("/projects/id/{project_id}/tracks/id/{track_id}/clips/id/{clip_id}", tags=["Clips"])
def delete_clip(project_id: int, track_id: int, clip_id: int, session: SessionDep,
        projects: ProjectRepoDep, tracks: TrackRepoDep, clips: ClipRepoDep):

    project, track = get_project_and_track(project_id, track_id, session, projects, tracks)
    clip = require_clip(
        clips.get_clip_by_id(clip_id, session)
    )

    if track.project_id == project.id:
        if clip.track_id == track.id:
            delete_recording(project.name, track.name, clip)
            clips.delete_clip(project, track, clip, session)

        else:
            raise HTTPException(status_code=404, detail="Track/Clip combination is invalid")
    else:
        raise HTTPException(status_code=404, detail="Project/Track combination is invalid")


def require_clip(clip: models.Clip | None) -> models.Clip:
    if clip is None:
        raise HTTPException(status_code=404, detail="Clip not found")
    return clip


def get_project_and_track(project_id: int, track_id: int, session: SessionDep,
        projects: ProjectRepoDep, tracks: TrackRepoDep):
    project = require_project(
        projects.get_project_by_id(project_id, session)
    )
    track = require_track(
        tracks.get_track_by_id(track_id, session)
    )
    return project, track