from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    student_id = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)

    student_profile = relationship("StudentProfile", back_populates="owner", uselist=False)
    parent_profile = relationship("ParentProfile", back_populates="owner", uselist=False)
    outing_requests = relationship("OutingRequest", back_populates="owner")


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    name = Column(String, index=True)
    program = Column(String)
    batch = Column(String)
    section = Column(String)
    mobile = Column(String, unique=True)

    owner = relationship("User", back_populates="student_profile")


class ParentProfile(Base):
    __tablename__ = "parent_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    father_name = Column(String)
    father_email = Column(String, nullable=True)
    father_phone = Column(String)
    mother_name = Column(String)
    mother_email = Column(String, nullable=True)
    mother_phone = Column(String)
    
    signature_png_path = Column(String, nullable=True)
    signature_hash = Column(String, nullable=True)
    consent_timestamp = Column(DateTime, nullable=True)
    consent_text = Column(Text, nullable=True)

    owner = relationship("User", back_populates="parent_profile")


class OutingRequest(Base):
    __tablename__ = "outing_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    purpose = Column(String, index=True)
    out_datetime = Column(DateTime)
    return_datetime = Column(DateTime)
    status = Column(String, default="pending") # e.g., pending, approved, rejected
    request_timestamp = Column(DateTime, server_default=func.now())

    owner = relationship("User", back_populates="outing_requests")
