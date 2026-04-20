from sqlalchemy.orm import Session
from datetime import datetime

from db.models import Project, Track, Clip
from repositories import ClipRepo


class Clips(ClipRepo):

    def create_clip(self,
                    project: Project,
                    track: Track,
                    clip_created_at: datetime,
                    session: Session) -> None:
        print("Creating clip")
        clip = Clip()
        clip.track_id = track.id
        clip.created_at = clip_created_at
        session.add(clip)
        track.updated_at = clip.created_at
        project.updated_at = clip.created_at
        try:
            session.commit()
        except Exception as e:
            print(f"Commit failed: {e}")

    def get_clips_from_track(self, track_id: int, session: Session) -> list[Clip]:
        return session.query(Clip).filter(Clip.track_id == track_id).all()

    def get_clip_by_id(self, clip_id: int, session: Session) -> Clip | None:
        return session.get(Clip, clip_id)

    def delete_clip(self, project: Project, track: Track, clip: Clip, session: Session) -> None:
        session.delete(clip)
        track.updated_at = datetime.now()
        project.updated_at = track.updated_at
        session.commit()