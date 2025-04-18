from sqlalchemy import Column, Integer, ForeignKey, Text, Boolean, String
from sqlalchemy.orm import relationship
from database import Base

# User 表
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True)
    email = Column(String(256), unique=True, index=True)
    first_name = Column(String(128))
    last_name = Column(String(128))
    hashed_password = Column(String(256))
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)

    essays = relationship("Essay", back_populates="user", cascade="all, delete-orphan")
    histories = relationship("History", back_populates="user", cascade="all, delete-orphan")


# Essay 表（论文表）
class Essay(Base):
    __tablename__ = "essays"

    id = Column(Integer, primary_key=True)
    text = Column(Text)

    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="essays")


# History 表（历史记录表）
class History(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(Text)  # 历史记录内容，例如 AI 对话、提示词等

    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="histories")
