from sqlalchemy.orm import Session
from datetime import datetime

from db.models import Project, Track, Clip
from repositories.interfaces import ClipRepo
from audio_engine import test_recording, AudioPlaybackEngine
from services import get_track_folder, get_clip_file


class Clips(ClipRepo):

    def create_recording(self, project: Project, track: Track, session: Session) -> None:
        clip = Clip()
        track_folder = get_track_folder(project.name, track.name)
        clip.track_id = track.id
        clip.created_at = datetime.now()
        session.add(clip)
        test_recording(track_folder, clip.created_at, duration=12, samplerate=44100)
        track.updated_at = clip.created_at
        project.updated_at = clip.created_at
        session.commit()

    def get_clips_from_track(self, track_id: int, session: Session) -> list[Clip]:
        return session.query(Clip).filter(Clip.track_id == track_id).all()

    def get_clip_by_id(self, clip_id: int, session: Session) -> Clip | None:
        return session.get(Clip, clip_id)

    def delete_clip(self, project: Project, track: Track, clip: Clip, session: Session) -> None:
        session.delete(clip)
        track.updated_at = datetime.now()
        project.updated_at = track.updated_at
        session.commit()