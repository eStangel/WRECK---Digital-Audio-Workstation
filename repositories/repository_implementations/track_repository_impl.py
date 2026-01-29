from sqlalchemy.orm import Session
from datetime import datetime

from db.models import Project, Track
from repositories.interfaces import TrackRepo
from services import safe_name


class Tracks(TrackRepo):

    def post_new_track(self, project_id: int, project: Project, name: str, session: Session) -> Track:
        track = Track()
        track.project_id = project_id
        track.name = safe_name(name)
        session.add(track)
        project.updated_at = datetime.now()
        session.commit()
        return track

    def get_all_tracks(self, session: Session) -> list[type[Track]]:
        return session.query(Track).order_by(Track.project_id.desc()).all()

    def get_tracks_of_project(self, project_id: int, session: Session) -> list[type[Track]]:
        return session.query(Track).filter(Track.project_id == project_id).all()

    def get_track_by_name(self, name: str, session: Session) -> Track | None:
        return session.query(Track).filter(Track.name == name).all()

    def get_track_by_id(self, track_id: int, session: Session) -> Track | None:
        return session.get(Track, track_id)

    def update_track_name(self, project: Project, track: Track, new_track_name: str, session:Session) -> None:
        track.name = safe_name(new_track_name)
        track.updated_at = datetime.now()
        project.updated_at = datetime.now()
        session.commit()


    def delete_track(self, track: Track, session: Session) -> None:
        session.delete(track)
        session.commit()
