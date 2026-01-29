from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing_extensions import Annotated

from db import get_session
from repositories import ProjectRepo
from repositories import TrackRepo
from api.dependencies import get_project_repo, get_track_repo
from services import create_new_track_folder, rename_track_folder


SessionDep = Annotated[Session, Depends(get_session)]
ProjectRepoDep = Annotated[ProjectRepo, Depends(get_project_repo)]
TrackRepoDep = Annotated[TrackRepo, Depends(get_track_repo)]
router = APIRouter(dependencies=[Depends(get_session), Depends(get_project_repo), Depends(get_track_repo)])


@router.post("/projects/id/{project_id}/tracks/{track_name}")
def post_track(project_id: int, track_name: str, session: SessionDep, projects: ProjectRepoDep, tracks: TrackRepoDep):
    project = projects.get_project_by_id(project_id, session)
    track = tracks.post_new_track(project_id, project, track_name, session)
    create_new_track_folder(track, project)


@router.get("/tracks")
def get_all_tracks(session: SessionDep, tracks: TrackRepoDep):
    return tracks.get_all_tracks(session)


@router.get("/projects/id/{project_id}/tracks")
def get_tracks_from_project(project_id: int, session: SessionDep, tracks: TrackRepoDep):
    project_tracks = tracks.get_tracks_of_project(project_id, session)
    if project_tracks is None:
        raise HTTPException(status_code=404, detail="Tracks not found")
    return project_tracks


@router.get("/tracks/name/{track_name}")
def get_track_by_name(track_name: str, session: SessionDep, tracks: TrackRepoDep):
    track = tracks.get_track_by_name(track_name, session)
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found")
    return track


@router.get("/tracks/id/{track_id}")
def get_track_by_id(track_id: int, session: SessionDep, tracks: TrackRepoDep):
    track = tracks.get_track_by_id(track_id, session)
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found")
    return track


@router.patch("/projects/id/{project_id}/tracks/id/{track_id}/new/{new_track_name}")
def update_track_name(
        project_id: int,
        track_id: int,
        new_track_name: str,
        session: SessionDep,
        projects: ProjectRepoDep,
        tracks: TrackRepoDep):

    project = projects.get_project_by_id(project_id, session)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")

    track = tracks.get_track_by_id(track_id, session)
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found")

    old_track_name = track.name
    tracks.update_track_name(project, track, new_track_name, session)
    rename_track_folder(project.name, old_track_name, new_track_name)


@router.delete("/tracks/id/{track_id}")
def delete_track(track_id:int, session: SessionDep, tracks: TrackRepoDep):
    track = tracks.get_track_by_id(track_id, session)
    if track is None:
        raise HTTPException(status_code=404, detail="Track not found")
    tracks.delete_track(track, session)
