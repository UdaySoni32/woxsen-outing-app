from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[EmailStr] = None

class EmailSchema(BaseModel):
    email: EmailStr

class OtpVerifySchema(EmailSchema):
    otp: str

class PasswordResetSchema(OtpVerifySchema):
    new_password: str

class UserBase(BaseModel):
    email: EmailStr
    student_id: str

class UserCreate(UserBase):
    password: str

class StudentProfileBase(BaseModel):
    # ... (content remains the same)
    name: str
    program: str
    batch: str
    section: str
    mobile: str

class StudentProfileCreate(StudentProfileBase):
    pass

class StudentProfile(StudentProfileBase):
    id: int
    user_id: int
    class Config:
        from_attributes = True

class ParentProfileBase(BaseModel):
    # ... (content remains the same)
    father_name: str
    father_email: Optional[EmailStr] = None
    father_phone: str
    mother_name: str
    mother_email: Optional[EmailStr] = None
    mother_phone: str
    signature_png_path: Optional[str] = None
    signature_hash: Optional[str] = None
    consent_timestamp: Optional[datetime] = None
    consent_text: Optional[str] = None

class ParentProfileCreate(ParentProfileBase):
    pass

class ParentProfile(ParentProfileBase):
    id: int
    user_id: int
    class Config:
        from_attributes = True

class SignatureCreate(BaseModel):
    signature_base64: str
    consent_text: str

class OutingRequestBase(BaseModel):
    # ... (content remains the same)
    purpose: str
    out_datetime: datetime
    return_datetime: datetime

class OutingRequestCreate(OutingRequestBase):
    pass

class OutingRequest(OutingRequestBase):
    id: int
    user_id: int
    status: str
    request_timestamp: datetime
    
    unique_pdf_id: Optional[str] = None
    pdf_path: Optional[str] = None
    pdf_generation_timestamp: Optional[datetime] = None
    
    razorpay_order_id: Optional[str] = None # New field

    student_profile: Optional[StudentProfile] = None
    parent_profile: Optional[ParentProfile] = None
    class Config:
        from_attributes = True


class User(UserBase):
    id: int
    is_active: bool
    email_verified: bool
    student_profile: Optional[StudentProfile] = None
    parent_profile: Optional[ParentProfile] = None
    outing_requests: List[OutingRequest] = []

    class Config:
        from_attributes = True
