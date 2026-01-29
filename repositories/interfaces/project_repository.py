from abc import ABC, abstractmethod
from sqlalchemy.orm import Session

from db.models import Project


class ProjectRepo(ABC):
    @abstractmethod
    def post_new_project(self, name:str, session: Session) -> Project:
        pass
    @abstractmethod
    def get_all_projects(self, session: Session) -> list[type[Project]]:
        pass
    @abstractmethod
    def get_project_by_name(self, name: str, session: Session) -> Project | None:
        pass
    @abstractmethod
    def get_project_by_id(self, project_id: int, session: Session) -> Project | None:
        pass
    @abstractmethod
    def update_project_name(self, project: Project, new_name: str, session: Session) -> None:
        pass
    @abstractmethod
    def delete_project(self, project: Project, session: Session) -> None:
        pass


