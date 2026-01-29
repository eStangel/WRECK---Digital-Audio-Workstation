from abc import ABC, abstractmethod
from sqlalchemy.orm import Session

from db.models import Project, Track

class TrackRepo(ABC):
    @abstractmethod
    def post_new_track(self, project_id: int, project: Project, name: str, session: Session) -> Track:
        pass
    @abstractmethod
    def get_all_tracks(self, session: Session) -> list[type[Track]]:
        pass
    @abstractmethod
    def get_tracks_of_project(self, project_id: int, session: Session) -> list[type[Track]]:
        pass
    @abstractmethod
    def get_track_by_name(self, name: str, session: Session) -> Track | None:
        pass
    @abstractmethod
    def get_track_by_id(self, track_id: int, session: Session) -> Track | None:
        pass
    @abstractmethod
    def update_track_name(self, project: Project, track: Track, new_track_name: str, session:Session) -> None:
        pass
    @abstractmethod
    def delete_track(self, track: Track, session: Session) -> None:
        pass
