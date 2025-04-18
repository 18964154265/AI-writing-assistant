from datetime import datetime, timedelta, timezone
from typing import Annotated, Dict, List, Optional
import requests

import os
import jwt
from fastapi import Depends, FastAPI, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jwt.exceptions import InvalidTokenError
from pydantic import BaseModel

from sqlalchemy.orm import Session

import crud, models, schemas
from database import SessionLocal, engine
from security import verify_password
from fastapi.responses import StreamingResponse
import json

from fastapi.middleware.cors import CORSMiddleware
from routers import upload, history, apply_collection

import chromadb

# to get a string like this run:
# openssl rand -hex 32
SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


models.Base.metadata.create_all(bind=engine)


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None

class Message(BaseModel):
    role: str
    content: str

class FeedbackRequest(BaseModel):
    messages: List[Message]
    collection:Optional[str] = None

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI()
for route in app.routes:
    print(route.path)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_session():
    with SessionLocal() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def authenticate_user(db: Session, username: str, password: str):
    user = crud.get_user_by_username(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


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

@app.get("/collections")
async def list_collections():
    client = chromadb.HttpClient(host="localhost", port=8002)
    collections = client.list_collections()
    return [collection.name for collection in collections]


@app.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: SessionDep
) -> Token:
    user = authenticate_user(db, form_data.username, form_data.password)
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


@app.get("/users/me/", response_model=schemas.User)
async def read_users_me(
    current_user: Annotated[schemas.User, Depends(get_current_active_user)],
):
    return current_user


@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: SessionDep):
    db_user = crud.get_user_by_username(db, user.username)
    if db_user:
        raise HTTPException(status_code=400, detail="Username already registered")
    return crud.create_user(db=db, user=user)


@app.get("/users/", response_model=schemas.UserList)
async def read_users(
        current_user: Annotated[schemas.User, Depends(get_current_active_user)],
        db: SessionDep,
        skip: int = 0,
        limit: int = 100,
):
    users = crud.get_users(db, skip=skip, limit=limit)
    return schemas.UserList(total=crud.count_users(db), users=users)


@app.get("/users/{user_id}", response_model=schemas.User)
async def read_user(
        current_user: Annotated[schemas.User, Depends(get_current_active_user)],
        user_id: int,
        db: SessionDep
):
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@app.get("/users/name/{username}", response_model=schemas.User)
async def read_user(
        current_user: Annotated[schemas.User, Depends(get_current_active_user)],
        username: str,
        db: SessionDep
):
    # print(current_user.username)
    db_user = crud.get_user_by_username(db, username=username)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


class PaperUploadRequest(BaseModel):
    url: str
    title: str


@app.post("/upload_paper/")
async def upload_paper(req: PaperUploadRequest):
    try:
        print(f"尝试下载论文: {req.url}")
        response = requests.get(req.url)
        if response.status_code != 200:
            raise HTTPException(status_code=400, detail="下载失败，可能 arXiv ID 错误")

        # 获取 backend 上一级目录（项目根目录）
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

        # 拼接 pdfs 路径
        pdfs_dir = os.path.join(project_root, "pdfs")
        os.makedirs(pdfs_dir, exist_ok=True)

        # 保存文件到 pdfs 目录
        file_path = os.path.join(pdfs_dir, f"{req.title}.pdf")
        with open(file_path, "wb") as f:
            f.write(response.content)

        print(f"论文已保存到 {file_path}")
        return {
            "message": "论文上传成功！",
            "file_path": file_path
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {str(e)}")

@app.post("/feedback/stream")
async def proxy_qwen_stream(request: FeedbackRequest):
    payload = request.dict()

    def stream_generator():
        with requests.post("http://127.0.0.1:8001/chat/stream", json=payload, stream=True, timeout=100) as resp:
            for line in resp.iter_lines():
                if line:
                    yield line + b"\n"
                    print(f"Received line: {line}")
    headers = {"Content-Type": "text/event-stream"}
    return StreamingResponse(stream_generator(), media_type="text/event-stream", headers=headers)

app.include_router(upload.router)
app.include_router(history.router)
app.include_router(apply_collection.router)