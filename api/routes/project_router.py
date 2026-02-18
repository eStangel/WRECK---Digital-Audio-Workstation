from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing_extensions import Annotated

from db import get_session, models
from repositories import ProjectRepo, TrackRepo, ClipRepo
from api.dependencies import get_project_repo, get_track_repo, get_clip_repo
from services import create_new_project_folder, rename_project_folder, delete_project_folder, delete_track_folder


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

@router.post("/projects", tags=["Projects"])
def post_project(name: str, session: SessionDep, projects: ProjectRepoDep):
    project = projects.post_new_project(name, session)
    create_new_project_folder(project)



@router.get("/projects", tags=["Projects"])
def get_all_projects(session: SessionDep, projects: ProjectRepoDep):
    return projects.get_all_projects(session)


@router.get("/projects/name/{project_name}", tags=["Projects"])
def get_project_by_name(project_name: str, session: SessionDep, projects: ProjectRepoDep):
    project = require_project(
        projects.get_project_by_name(project_name, session)
    )
    return project


@router.get("/projects/id/{project_id}", tags=["Projects"])
def get_project_by_id(project_id: int, session: SessionDep, projects: ProjectRepoDep):
    project = require_project(
        projects.get_project_by_id(project_id, session)
    )
    return project


@router.patch("/projects/id/{project_id}/new/{new_project_name}", tags=["Projects"])
def update_project_name(project_id: int, new_project_name: str, session: SessionDep, projects: ProjectRepoDep):
    project = require_project(
        projects.get_project_by_id(project_id, session)
    )
    old_project_name = project.name
    projects.update_project_name(project, new_project_name, session)
    rename_project_folder(old_project_name, new_project_name)


@router.delete("/projects/id/{project_id}", tags=["Projects"])
def delete_project(
        project_id: int, session: SessionDep,
        projects: ProjectRepoDep, tracks: TrackRepoDep, clips: ClipRepoDep
):

    project = require_project(
        projects.get_project_by_id(project_id, session)
    )

    project_tracks = tracks.get_tracks_of_project(project_id, session)
    if project_tracks is None:
        raise HTTPException(status_code=404, detail="Tracks not found")

    for track in project_tracks:
        track_clips = clips.get_clips_from_track(track.id, session)
        if track_clips is None:
            raise HTTPException(status_code=404, detail="Clips not found")
        delete_track_folder(project.name, track.name, track_clips)

    delete_project_folder(project.name)
    projects.delete_project(project, session)


def require_project(project: models.Project | None) -> models.Project:
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project