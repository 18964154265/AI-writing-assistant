from sqlalchemy.orm import Session
import schemas
import models
from security import get_password_hash


# ---------------------- 用户操作 ----------------------

def create_user(db: Session, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(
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


def get_user(db: Session, user_id: int):
    return (
        db.query(models.User)
        .filter(models.User.id == user_id)
        .options(
            # 加载关联 essays 和 histories
            models.orm.joinedload(models.User.essays),
            models.orm.joinedload(models.User.histories),
        )
        .first()
    )


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.User).offset(skip).limit(limit).all()


def count_users(db: Session):
    return db.query(models.User).count()


# ---------------------- Essay 操作 ----------------------

def create_essay(db: Session, essay: schemas.EssayCreate):
    db_essay = models.Essay(
        text=essay.text,
        user_id=essay.user_id
    )
    db.add(db_essay)
    db.commit()
    db.refresh(db_essay)
    return db_essay


def get_essay(db: Session, essay_id: int):
    return db.query(models.Essay).filter(models.Essay.id == essay_id).first()


# ---------------------- History 操作 ----------------------

def create_history(db: Session, history: schemas.HistoryCreate):
    db_history = models.History(
        text=history.text,
        user_id=history.user_id  # ✅ 更新为 user_id
    )
    db.add(db_history)
    db.commit()
    db.refresh(db_history)
    return db_history


def get_history(db: Session, history_id: int):
    return db.query(models.History).filter(models.History.id == history_id).first()
