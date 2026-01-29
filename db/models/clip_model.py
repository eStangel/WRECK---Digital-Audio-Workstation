from sqlmodel import Field
from sqlalchemy.orm import relationship
from datetime import datetime

from .base_model_class import Base


class Clip(Base, table=True):
    __allow_unmapped__ = True
    id: int | None = Field(default=None, primary_key=True)
    track_id: int = Field(foreign_key="track.id")
    created_at: datetime = Field(default_factory=datetime.now)
    track = relationship("Track", back_populates="clips")