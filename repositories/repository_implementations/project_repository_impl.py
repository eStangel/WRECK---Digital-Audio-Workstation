from sqlalchemy.orm import Session
from datetime import datetime

from db.models import Project
from repositories.interfaces import ProjectRepo
from services import safe_name

class Projects(ProjectRepo):

    def post_new_project(self, name: str, session: Session) -> Project:
        project = Project()
        project.name = safe_name(name)
        session.add(project)
        session.commit()
        return project

    def get_all_projects(self, session: Session) -> list[type[Project]]:
        return session.query(Project).order_by(Project.id.desc()).all()

    def get_project_by_name(self, name: str, session: Session) -> Project | None:
        return session.query(Project).filter(Project.name == name).first()

    def get_project_by_id(self, project_id: int, session: Session) -> Project | None:
        return session.get(Project, project_id)

    def update_project_name(self, project: Project, new_name: str, session: Session) -> None:
        project.name = safe_name(new_name)
        project.updated_at = datetime.now()
        session.commit()

    def delete_project(self, project: Project, session: Session) -> None:
        session.delete(project)
        session.commit()