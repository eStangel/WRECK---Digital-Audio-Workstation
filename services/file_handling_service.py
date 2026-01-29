from pathlib import Path
from typing import cast, Iterable
from sqlalchemy.orm import Session

from db import get_session, models

BASE_DIR = Path.home() / "WRECK_Projects"
BASE_DIR.mkdir(exist_ok=True)


def safe_name(name: str) -> str:
    return "".join(c for c in name if c not in r'\/:*?"<>|')


def create_project_folders(project: models.Project, base_dir=BASE_DIR):
    project_dir = base_dir / safe_name(project.name)
    project_dir.mkdir(exist_ok=True)
    tracks = cast(Iterable[models.Track], project.tracks)
    for track in tracks:
        track_dir = project_dir / safe_name(track.name)
        track_dir.mkdir(exist_ok=True)


def create_filesystem_from_db(db_session: Session):
    projects = cast(list[models.Project], db_session.query(models.Project).all())
    for project in projects:
        create_project_folders(project)


def create_new_project_folder(project: models.Project, base_dir=BASE_DIR):
    project_dir = base_dir / safe_name(project.name)
    project_dir.mkdir(exist_ok=True)


def create_new_track_folder(track: models.Track, project: models.Project, base_dir=BASE_DIR):
    track_dir = base_dir / safe_name(project.name) / safe_name(track.name)
    track_dir.mkdir(exist_ok=True)


def rename_folder(old_path: Path, new_path: Path) -> None:
    if not old_path.exists():
        raise FileNotFoundError(f"{old_path} does not exist")
    if new_path.exists():
        raise FileExistsError(f"{new_path} already exists")
    old_path.rename(new_path)


def rename_project_folder(old_name: str, new_name: str, base_dir=BASE_DIR):
    old_dir = base_dir / safe_name(old_name)
    new_dir = base_dir / safe_name(new_name)
    rename_folder(old_dir, new_dir)


def rename_track_folder(project_name: str, old_track_name: str, new_track_name:str, base_dir=BASE_DIR):
    project_dir = base_dir / safe_name(project_name)
    old_dir = project_dir / safe_name(old_track_name)
    new_dir = project_dir / safe_name(new_track_name)
    rename_folder(old_dir, new_dir)


if __name__ == "__main__":
    session = next(get_session())
    try:
        create_filesystem_from_db(session)
    finally:
        session.close()