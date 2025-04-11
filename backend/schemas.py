from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime



 # 摘要创建模型
class AbstractCreate(BaseModel):
     text: str  # 摘要内容

     class Config:
         orm_mode = True

 # 标题创建模型
class TitleCreate(BaseModel):
     text: str  # 标题内容

     class Config:
         orm_mode = True

 # 正文创建模型
class ContentCreate(BaseModel):
     text: str  # 正文内容

     class Config:
         orm_mode = True

 # 引用文献创建模型
class ReferenceCreate(BaseModel):
     text: str  # 引用文献内容

     class Config:
         orm_mode = True

 # 返回的摘要模型
class Abstract(AbstractCreate):
     essay_id: int  # essay_id 作为主键

     class Config:
         orm_mode = True

 # 返回的标题模型
class Title(TitleCreate):
     essay_id: int  # essay_id 作为主键

     class Config:
         orm_mode = True

 # 返回的正文模型
class Content(ContentCreate):
     essay_id: int  # essay_id 作为主键

     class Config:
         orm_mode = True

 # 返回的引用文献模型
class Reference(ReferenceCreate):
     essay_id: int  # essay_id 作为主键

     class Config:
         orm_mode = True

 # 论文标题列表模型
class TitleList(BaseModel):
     total: int
     titles: List[Title]

 # 论文摘要列表模型
class AbstractList(BaseModel):
     total: int
     abstracts: List[Abstract]

 # 论文正文列表模型
class ContentList(BaseModel):
     total: int
     contents: List[Content]

 # 论文引用文献列表模型
class ReferenceList(BaseModel):
     total: int
     references: List[Reference]


class EssayBase(BaseModel):
    pass  # 可根据需要添加额外字段

class Essay(EssayBase):
    id: int
    abstract: Optional[Abstract]
    content: Optional[Content]
    reference: Optional[Reference]
    title: Optional[Title]

    class Config:
        orm_mode = True

class UserBase(BaseModel):
    username: str
    email: str
    first_name: str
    last_name: str


class UserCreate(UserBase):
    password: str

class EssayCreate(EssayBase):
    id:int

class User(UserBase):
    id: int
    is_active: bool
    is_superuser: bool
    essay: Optional[Essay]  # 关联的 Essay 信息

    class Config:
        orm_mode = True


class UserList(BaseModel):
    total: int
    users: List[User]


class ChatRequest(BaseModel):
    prompt: str


class ChatResponse(BaseModel):
    response: str