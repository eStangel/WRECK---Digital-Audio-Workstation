import os
import jwt
from datetime import datetime, timedelta
from typing_extensions import Annotated
from jwt.exceptions import InvalidTokenError
from fastapi import Depends, APIRouter, HTTPException, status, Form
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from pydantic import BaseModel, SecretStr
from pwdlib import PasswordHash
from dotenv import load_dotenv

from db import models, get_session
from repositories import UserRepo
from api.dependencies import get_user_repo

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY not found")

SessionDep = Annotated[Session, Depends(get_session)]
UserRepoDep = Annotated[UserRepo, Depends(get_user_repo)]


ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

router = APIRouter()


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class UserInDB(BaseModel):
    hashed_password: str


class UserCreate(BaseModel):
    username: str
    password: SecretStr
    full_name: str | None = None



password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("dummypassword")


def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)


def get_password_hash(password):
    return password_hash.hash(password.get_secret_value())


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now() + expires_delta
    else:
        expire = datetime.now() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
        session: SessionDep,
        users: UserRepoDep
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = users.get_user_by_username(token_data.username, session)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: Annotated[models.User, Depends(get_current_user)],
):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


@router.post("/register", tags=["Authentication"])
def register_user(
    session: SessionDep,
    users: UserRepoDep,
    username: str = Form(...),
    password: SecretStr = Form(...),
    full_name: str = Form(...),

):
    existing_user = users.get_user_by_username(username, session)

    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed_password = get_password_hash(password)

    user = models.User(
        username=username,
        full_name=full_name,
        hashed_password=hashed_password,
        disabled=False
    )

    users.create_user(user, session)

    return {"username": user.username}


@router.post("/token", tags=["Authentication"])
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
    users: UserRepoDep
) -> Token:
    user = users.authenticate_user(form_data.username, form_data.password, session)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@router.get("/users/me/", tags=["Authentication"])
async def read_users_me(
    current_user: Annotated[models.User, Depends(get_current_active_user)],
) -> models.User:
    return current_user


@router.get("/users/me/items/", tags=["Authentication"])
async def read_own_items(
    current_user: Annotated[models.User, Depends(get_current_active_user)],
):
    return {"owner": current_user.username}