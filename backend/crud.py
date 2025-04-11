from sqlalchemy.orm import Session
from models import Abstract, Title, Content, Reference
import schemas
import models

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)  # 假设你有一个加密密码的工具函数
    db_user = User(
        username=user.username,
        email=user.email,
        first_name=user.first_name,
        last_name=user.last_name,
        hashed_password=hashed_password,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

# 创建 Essay
def create_essay(db: Session, essay: schemas.EssayCreate):
    db_essay = Essay(
        abstract_id=essay.abstract_id,
        content_id=essay.content_id,
        reference_id=essay.reference_id,
    )
    db.add(db_essay)
    db.commit()
    db.refresh(db_essay)
    return db_essay


# 创建摘要
def create_abstract(db: Session, abstract: schemas.AbstractCreate, essay_id: int):
    db_abstract = Abstract(
        text=abstract.text,
        essay_id=essay_id  # 使用 essay_id 作为主键和外键
    )
    db.add(db_abstract)
    db.commit()
    db.refresh(db_abstract)
    return db_abstract

# 创建标题
def create_title(db: Session, title: schemas.TitleCreate, essay_id: int):
    db_title = Title(
        text=title.text,
        essay_id=essay_id  # 使用 essay_id 作为主键和外键
    )
    db.add(db_title)
    db.commit()
    db.refresh(db_title)
    return db_title

# 创建正文
def create_content(db: Session, content: schemas.ContentCreate, essay_id: int):
    db_content = Content(
        text=content.text,
        essay_id=essay_id  # 使用 essay_id 作为主键和外键
    )
    db.add(db_content)
    db.commit()
    db.refresh(db_content)
    return db_content

# 创建引用文献
def create_reference(db: Session, reference: schemas.ReferenceCreate, essay_id: int):
    db_reference = Reference(
        text=reference.text,
        essay_id=essay_id  # 使用 essay_id 作为主键和外键
    )
    db.add(db_reference)
    db.commit()
    db.refresh(db_reference)
    return db_reference

# 获取所有摘要
def get_abstracts(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Abstract).offset(skip).limit(limit).all()

# 获取所有标题
def get_titles(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Title).offset(skip).limit(limit).all()

# 获取所有正文
def get_contents(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Content).offset(skip).limit(limit).all()

# 获取所有引用文献
def get_references(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Reference).offset(skip).limit(limit).all()

# 获取单个摘要
def get_abstract_by_essay_id(db: Session, essay_id: int):
    return db.query(Abstract).filter(Abstract.essay_id == essay_id).first()

# 获取单个标题
def get_title_by_essay_id(db: Session, essay_id: int):
    return db.query(Title).filter(Title.essay_id == essay_id).first()

# 获取单个正文
def get_content_by_essay_id(db: Session, essay_id: int):
    return db.query(Content).filter(Content.essay_id == essay_id).first()

# 获取单个引用文献
def get_reference_by_essay_id(db: Session, essay_id: int):
    return db.query(Reference).filter(Reference.essay_id == essay_id).first()

def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()


def count_users(db: Session):
    return db.query(models.User).count()