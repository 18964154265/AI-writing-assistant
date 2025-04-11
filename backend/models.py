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
    essay_id = Column(Integer, ForeignKey('essays.id'), unique=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)

    essay = relationship("Essay", back_populates="user")


# Essay 表
class Essay(Base):
    __tablename__ = "essays"

    id = Column(Integer, primary_key=True)

    abstract = relationship("Abstract", uselist=False, back_populates="essay", foreign_keys="[Abstract.id]")
    content = relationship("Content", uselist=False, back_populates="essay", foreign_keys="[Content.id]")
    reference = relationship("Reference", uselist=False, back_populates="essay", foreign_keys="[Reference.id]")
    title = relationship("Title", uselist=False, back_populates="essay", foreign_keys="[Title.id]")

    user = relationship("User", back_populates="essay")


# 下面 4 个表都用 essay_id 作为主键+外键
class Abstract(Base):
    __tablename__ = "abstracts"

    id = Column(Integer, ForeignKey("essays.id"), primary_key=True)
    text = Column(Text)

    essay = relationship("Essay", back_populates="abstract", foreign_keys=[id])


class Content(Base):
    __tablename__ = "contents"

    id = Column(Integer, ForeignKey("essays.id"), primary_key=True)
    text = Column(Text)

    essay = relationship("Essay", back_populates="content", foreign_keys=[id])


class Reference(Base):
    __tablename__ = "references"

    id = Column(Integer, ForeignKey("essays.id"), primary_key=True)
    text = Column(Text)

    essay = relationship("Essay", back_populates="reference", foreign_keys=[id])


class Title(Base):
    __tablename__ = "titles"

    id = Column(Integer, ForeignKey("essays.id"), primary_key=True)
    text = Column(Text)

    essay = relationship("Essay", back_populates="title", foreign_keys=[id])
