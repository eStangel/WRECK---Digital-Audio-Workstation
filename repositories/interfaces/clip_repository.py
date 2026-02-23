from abc import ABC, abstractmethod
from sqlalchemy.orm import Session
from db.models import Project, Track, Clip


class ClipRepo(ABC):
    @abstractmethod
    def create_recording(self, project: Project, track: Track, session: Session) -> None:
        pass
    @abstractmethod
    def get_clips_from_track(self, track_id: int, session: Session) -> list[Clip]:
        pass
    @abstractmethod
    def get_clip_by_id(self, clip_id: int, session: Session) -> Clip | None:
        pass
    @abstractmethod
    def delete_clip(self, project: Project, track: Track, clip: Clip, session: Session) -> None:
        pass