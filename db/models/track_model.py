from sqlmodel import Field
from sqlalchemy.orm import relationship
from datetime import datetime

from .base_model_class import Base


class Track(Base, table=True):
    __allow_unmapped__ = True
    id: int | None = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    name: str
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime | None = Field(default=None)
    project = relationship(
        "Project",
        back_populates="tracks",
    )
    clips = relationship(
        "Clip",
        back_populates="track",
        cascade="all, delete-orphan",
        lazy="selectin"
    )
