from sqlmodel import Field
from sqlalchemy.orm import relationship
from datetime import datetime

from .base_model_class import Base


class Project(Base, table=True):
    __allow_unmapped__ = True
    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(unique=True)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime | None = Field(default=None)
    tracks = relationship(
        "Track",
        back_populates="project",
        cascade="all, delete-orphan",
        lazy="selectin",
    )