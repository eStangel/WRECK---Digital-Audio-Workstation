from sqlmodel import SQLModel
from sqlalchemy.orm import RelationshipProperty

class Base(SQLModel):
    """Base Class for db models to avoid circular imports."""
    __abstract__ = True

    model_config = {
        "ignored_types": (RelationshipProperty,),
    }