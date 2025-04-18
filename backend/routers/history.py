from fastapi import APIRouter, Depends, HTTPException
from fastapi import FastAPI, status, Request
from typing import Annotated
from sqlalchemy.orm import Session
from database import get_db, SessionLocal
import models, schemas, crud
from schemas import User  # 用于 Annotated
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
import jwt
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
# Dependency
def get_session():
    with SessionLocal() as session:
        yield session
SessionDep = Annotated[Session, Depends(get_session)]

async def get_current_user(
        token: Annotated[str, Depends(oauth2_scheme)],
        db: SessionDep
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except InvalidTokenError:
        raise credentials_exception
    user = crud.get_user_by_username(db, username=token_data.username)
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(
    current_user: Annotated[schemas.User, Depends(get_current_user)],
):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

router = APIRouter()
SessionDep = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[User, Depends(get_current_active_user)]



@router.post("/history/")
def create_history(
    history: schemas.HistoryCreate,
    db: SessionDep,
    current_user: CurrentUser
):
    return crud.create_history(db, history, user_id=current_user.id)

@router.post("/essay/")
def create_essay(
    essay: schemas.EssayCreate,
    db: SessionDep,
    current_user: CurrentUser
):
    return crud.create_essay(db, essay, user_id=current_user.id)



@router.get("/history/list")
def get_my_history(
    db: SessionDep,
    current_user: CurrentUser
):
    histories = (
        db.query(models.History)
        .filter(models.History.user_id == current_user.id)
        .order_by(models.History.id.desc())
        .limit(10)
        .all()
    )
    return [{"id": h.id, "text": h.text} for h in histories]