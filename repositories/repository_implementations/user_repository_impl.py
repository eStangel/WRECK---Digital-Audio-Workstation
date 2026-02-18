from sqlalchemy.orm import Session
from pwdlib import PasswordHash

from db.models import User
from repositories.interfaces import UserRepo


password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("dummypassword")



class Users(UserRepo):

    def get_user_by_username(self, username:str, session: Session) -> User | None:
        return session.query(User).filter(User.username == username).first()

    def authenticate_user(self, username: str, password: str, session: Session) -> User | bool:
        user = self.get_user_by_username(username, session)
        if not user:
            self.verify_password(password, DUMMY_HASH)
            return False
        if not self.verify_password(password, user.hashed_password):
            return False
        return user

    def verify_password(self, plain_password, hashed_password) -> bool:
        return password_hash.verify(plain_password, hashed_password)

    def create_user(self, user: User, session: Session) -> None:
        session.add(user)
        session.commit()
