from abc import ABC, abstractmethod
from sqlalchemy.orm import Session

from db.models import User


class UserRepo(ABC):
    @abstractmethod
    def get_user_by_username(self, username:str, session: Session) -> User | None:
        pass
    @abstractmethod
    def authenticate_user(self, username: str, password: str, session: Session) -> User | bool:
        pass
    @abstractmethod
    def verify_password(self, plain_password, hashed_password) -> bool:
        pass
    @abstractmethod
    def create_user(self, user: User, session: Session) -> None:
        pass