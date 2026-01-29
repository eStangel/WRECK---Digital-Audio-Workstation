from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing_extensions import Annotated

from db import get_session
from repositories import ProjectRepo
from api.dependencies import get_project_repo
from services import create_new_project_folder, rename_project_folder


SessionDep = Annotated[Session, Depends(get_session)]
ProjectRepoDep = Annotated[ProjectRepo, Depends(get_project_repo)]
router = APIRouter(dependencies=[Depends(get_session), Depends(get_project_repo)])


@router.post("/projects")
def post_project(name: str, session: SessionDep, projects: ProjectRepoDep):
    project = projects.post_new_project(name, session)
    create_new_project_folder(project)



@router.get("/projects")
def get_all_projects(session: SessionDep, projects: ProjectRepoDep):
    return projects.get_all_projects(session)


@router.get("/projects/name/{project_name}")
def get_project_by_name(project_name: str, session: SessionDep, projects: ProjectRepoDep):
    project = projects.get_project_by_name(project_name, session)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/projects/id/{project_id}")
def get_project_by_id(project_id: int, session: SessionDep, projects: ProjectRepoDep):
    project = projects.get_project_by_id(project_id, session)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.patch("/projects/id/{project_id}/new/{new_project_name}")
def update_project_name(project_id: int, new_project_name: str, session: SessionDep, projects: ProjectRepoDep):
    project = projects.get_project_by_id(project_id, session)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    old_project_name = project.name
    projects.update_project_name(project, new_project_name, session)
    rename_project_folder(old_project_name, new_project_name)


@router.delete("/projects/id/{project_id}")
def delete_project(project_id: int, session: SessionDep, projects: ProjectRepoDep):
    project = projects.get_project_by_id(project_id, session)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    projects.delete_project(project, session)
