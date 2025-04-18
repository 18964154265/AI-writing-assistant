from typing import List, Optional
from pydantic import BaseModel

# ---------------------- Essay ----------------------

class EssayBase(BaseModel):
    text: str


class EssayCreate(EssayBase):
    user_id: int  # 新增字段：创建论文的用户ID


class Essay(EssayBase):
    id: int
    user_id: int

    class Config:
        orm_mode = True


# ---------------------- History ----------------------

class HistoryBase(BaseModel):
    text: str


class HistoryCreate(HistoryBase):
    user_id: int  # 新增字段：创建历史记录的用户ID


class History(HistoryBase):
    id: int
    user_id: int

    class Config:
        orm_mode = True

# ---------------------- User ----------------------

class UserBase(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str


class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    essays: List[Essay] = []
    histories: List[History] = []

    class Config:
        orm_mode = True


class UserList(BaseModel):
    total: int
    users: List[User]



# ---------------------- Chat ----------------------

class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    response: str



# ---------------------- Forward Refs ----------------------

Essay.update_forward_refs()
User.update_forward_refs()
