from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base
from datetime import datetime, timedelta

def get_otp_expiry_time():
    return datetime.utcnow() + timedelta(minutes=10) # OTPs are valid for 10 minutes

class User(Base):
    __tablename__ = "users"
    # ... (content remains the same)
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    student_id = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    email_verified = Column(Boolean, default=False)
    student_profile = relationship("StudentProfile", back_populates="owner", uselist=False)
    parent_profile = relationship("ParentProfile", back_populates="owner", uselist=False)
    outing_requests = relationship("OutingRequest", back_populates="owner")


class StudentProfile(Base):
    __tablename__ = "student_profiles"
    # ... (content remains the same)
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
    # ... (content remains the same)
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
    status = Column(String, default="pending") # pending -> generated -> paid -> complete
    request_timestamp = Column(DateTime, server_default=func.now())
    
    # PDF Generation Details
    unique_pdf_id = Column(String, unique=True, nullable=True, index=True)
    pdf_path = Column(String, nullable=True)
    pdf_generation_timestamp = Column(DateTime, nullable=True)

    # Payment Details
    razorpay_order_id = Column(String, nullable=True)
    razorpay_payment_id = Column(String, nullable=True)
    razorpay_signature = Column(String, nullable=True)

    owner = relationship("User", back_populates="outing_requests")


class OTP(Base):
    __tablename__ = "otps"
    # ... (content remains the same)
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, index=True)
    otp_code = Column(String)
    expires_at = Column(DateTime, default=get_otp_expiry_time)
    used = Column(Boolean, default=False)