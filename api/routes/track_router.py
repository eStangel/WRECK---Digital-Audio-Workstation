from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing_extensions import Annotated

from db import get_session, models
from repositories import ProjectRepo, TrackRepo, ClipRepo
from api.dependencies import get_project_repo, get_track_repo, get_clip_repo
from services import create_new_track_folder, rename_track_folder, delete_track_folder
from api.routes.project_router import require_project

SessionDep = Annotated[Session, Depends(get_session)]
ProjectRepoDep = Annotated[ProjectRepo, Depends(get_project_repo)]
TrackRepoDep = Annotated[TrackRepo, Depends(get_track_repo)]
ClipRepoDep = Annotated[ClipRepo, Depends(get_clip_repo)]
router = APIRouter(dependencies=[
                                    Depends(get_session),
                                    Depends(get_project_repo),
                                    Depends(get_track_repo),
                                    Depends(get_clip_repo)
                                ])


@router.post("/projects/id/{project_id}/tracks/{track_name}", tags=["Tracks"])
def post_track(project_id: int, track_name: str, session: SessionDep, projects: ProjectRepoDep, tracks: TrackRepoDep):
    project = projects.get_project_by_id(project_id, session)
    track = tracks.post_new_track(project_id, project, track_name, session)
    create_new_track_folder(track, project)


@router.get("/tracks", tags=["Tracks"])
def get_all_tracks(session: SessionDep, tracks: TrackRepoDep):
    return tracks.get_all_tracks(session)


@router.get("/projects/id/{project_id}/tracks", tags=["Tracks"])
def get_tracks_from_project(project_id: int, session: SessionDep, tracks: TrackRepoDep):
    project_tracks = tracks.get_tracks_of_project(project_id, session)
    if project_tracks is None:
        raise HTTPException(status_code=404, detail="Tracks not found")
    return project_tracks


@router.get("/tracks/name/{track_name}", tags=["Tracks"])
def get_track_by_name(track_name: str, session: SessionDep, tracks: TrackRepoDep):
    track = require_track(
        tracks.get_track_by_name(track_name, session)
    )
    return track


@router.get("/tracks/id/{track_id}", tags=["Tracks"])
def get_track_by_id(track_id: int, session: SessionDep, tracks: TrackRepoDep):
    track = require_track(
        tracks.get_track_by_id(track_id, session)
    )
    return track


@router.patch("/projects/id/{project_id}/tracks/id/{track_id}/new/{new_track_name}", tags=["Tracks"])
def update_track_name(
        project_id: int,
        track_id: int,
        new_track_name: str,
        session: SessionDep,
        projects: ProjectRepoDep,
        tracks: TrackRepoDep):

    project = require_project(
        projects.get_project_by_id(project_id, session)
    )

    track = require_track(
        tracks.get_track_by_id(track_id, session)
    )

    old_track_name = track.name
    tracks.update_track_name(project, track, new_track_name, session)
    rename_track_folder(project.name, old_track_name, new_track_name)


@router.delete("/projects/id/{project_id}/tracks/id/{track_id}", tags=["Tracks"])
def delete_track(
        project_id: int,
        track_id:int,
        session: SessionDep,
        projects: ProjectRepoDep,
        tracks: TrackRepoDep,
        clips: ClipRepoDep):

    project = require_project(
        projects.get_project_by_id(project_id, session)
    )
    track = require_track(
        tracks.get_track_by_id(track_id, session)
    )
    track_clips = clips.get_clips_from_track(track_id, session)
    if track_clips is None:
        raise HTTPException(status_code=404, detail="Clips not found")
    delete_track_folder(project.name, track.name, track_clips)
    tracks.delete_track(track, session)



def require_track(track: models.Track | None) -> models.Track:
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found")
    return track

