from sqlalchemy.orm import Session, joinedload
import uuid
import random

from . import models, schemas, auth, config
from datetime import datetime, timedelta
import razorpay

client = razorpay.Client(auth=(config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET))

def get_user_by_email(db: Session, email: str):
    # ... (existing function)
    return db.query(models.User).filter(models.User.email == email).first()

def get_user_by_student_id(db: Session, student_id: str):
    # ... (existing function)
    return db.query(models.User).filter(models.User.student_id == student_id).first()

def create_user(db: Session, user: schemas.UserCreate, hashed_password: str):
    # ... (existing function)
    db_user = models.User(
        email=user.email,
        student_id=user.student_id,
        hashed_password=hashed_password,
        email_verified=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
# ... (profile functions remain the same) ...
def get_student_profile(db: Session, user_id: int):
    return db.query(models.StudentProfile).filter(models.StudentProfile.user_id == user_id).first()
def create_student_profile(db: Session, student_profile: schemas.StudentProfileCreate, user_id: int):
    db_student_profile = models.StudentProfile(**student_profile.dict(), user_id=user_id)
    db.add(db_student_profile)
    db.commit()
    db.refresh(db_student_profile)
    return db_student_profile
def update_student_profile(db: Session, user_id: int, student_profile: schemas.StudentProfileCreate):
    db_student_profile = db.query(models.StudentProfile).filter(models.StudentProfile.user_id == user_id).first()
    if db_student_profile:
        for key, value in student_profile.dict(exclude_unset=True).items():
            setattr(db_student_profile, key, value)
        db.commit()
        db.refresh(db_student_profile)
    return db_student_profile
def get_parent_profile(db: Session, user_id: int):
    return db.query(models.ParentProfile).filter(models.ParentProfile.user_id == user_id).first()
def create_parent_profile(db: Session, parent_profile: schemas.ParentProfileCreate, user_id: int):
    db_parent_profile = models.ParentProfile(**parent_profile.dict(), user_id=user_id)
    db.add(db_parent_profile)
    db.commit()
    db.refresh(db_parent_profile)
    return db_parent_profile
def update_parent_profile(db: Session, user_id: int, parent_profile: schemas.ParentProfileCreate):
    db_parent_profile = db.query(models.ParentProfile).filter(models.ParentProfile.user_id == user_id).first()
    if db_parent_profile:
        parent_fields = ["father_name", "father_email", "father_phone", "mother_name", "mother_email", "mother_phone"]
        signature_invalidated = False
        for field in parent_fields:
            if getattr(db_parent_profile, field) != getattr(parent_profile, field):
                signature_invalidated = True
                break
        for key, value in parent_profile.dict(exclude_unset=True).items():
            setattr(db_parent_profile, key, value)
        if signature_invalidated:
            db_parent_profile.signature_png_path = None
            db_parent_profile.signature_hash = None
            db_parent_profile.consent_timestamp = None
            db_parent_profile.consent_text = None
        db.commit()
        db.refresh(db_parent_profile)
    return db_parent_profile
def record_parent_signature(db: Session, user_id: int, signature_data: dict):
    db_parent_profile = db.query(models.ParentProfile).filter(models.ParentProfile.user_id == user_id).first()
    if db_parent_profile:
        db_parent_profile.signature_png_path = signature_data["signature_png_path"]
        db_parent_profile.signature_hash = signature_data["signature_hash"]
        db_parent_profile.consent_timestamp = datetime.utcnow()
        db_parent_profile.consent_text = signature_data["consent_text"]
        db.commit()
        db.refresh(db_parent_profile)
    return db_parent_profile
def create_outing_request(db: Session, request: schemas.OutingRequestCreate, user_id: int):
    # ... (existing function)
    db_request = models.OutingRequest(**request.dict(), user_id=user_id)
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request
def get_user_outing_requests(db: Session, user_id: int):
    # ... (existing function)
    return db.query(models.OutingRequest).filter(models.OutingRequest.user_id == user_id).all()
def get_outing_request_by_id(db: Session, request_id: int, user_id: int):
    # ... (existing function)
    return db.query(models.OutingRequest).filter(models.OutingRequest.id == request_id, models.OutingRequest.user_id == user_id).first()
def update_request_with_pdf_details(db: Session, request_id: int):
    # ... (existing function)
    db_request = db.query(models.OutingRequest).filter(models.OutingRequest.id == request_id).first()
    if db_request:
        db_request.unique_pdf_id = str(uuid.uuid4())
        db_request.pdf_path = f"backend/generated_pdfs/{db_request.unique_pdf_id}.pdf"
        db_request.pdf_generation_timestamp = datetime.utcnow()
        db_request.status = "generated" # Status moves to 'generated' here
        db.commit()
        db.refresh(db_request)
    return db_request

# --- OTP and User Management Functions ---
def create_otp(db: Session, email: str) -> str:
    # ... (existing function)
    db.query(models.OTP).filter(models.OTP.email == email).update({"used": True})
    otp_code = str(random.randint(100000, 999999))
    db_otp = models.OTP(email=email, otp_code=otp_code)
    db.add(db_otp)
    db.commit()
    db.refresh(db_otp)
    return otp_code
def verify_otp(db: Session, email: str, otp: str) -> Optional[models.OTP]:
    # ... (existing function)
    now = datetime.utcnow()
    return db.query(models.OTP).filter(models.OTP.email == email, models.OTP.otp_code == otp, models.OTP.used == False, models.OTP.expires_at > now).first()
def mark_otp_as_used(db: Session, otp_record: models.OTP):
    # ... (existing function)
    otp_record.used = True
    db.commit()
def set_user_password(db: Session, user: models.User, new_password: str):
    # ... (existing function)
    user.hashed_password = auth.get_password_hash(new_password)
    db.commit()
    db.refresh(user)
    return user

# --- New Payment Functions ---

def store_razorpay_order_id(db: Session, request_id: int, order_id: str):
    db_request = db.query(models.OutingRequest).filter(models.OutingRequest.id == request_id).first()
    if db_request:
        db_request.razorpay_order_id = order_id
        db.commit()
        db.refresh(db_request)
    return db_request

def verify_payment_and_update_request(db: Session, order_id: str, payment_id: str, signature: str):
    try:
        # Verify payment signature
        client.utility.verify_payment_signature({
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        })
    except razorpay.errors.SignatureVerificationError:
        return None # Return None if signature is not valid

    db_request = db.query(models.OutingRequest).filter(models.OutingRequest.razorpay_order_id == order_id).first()
    if db_request:
        db_request.razorpay_payment_id = payment_id
        db_request.razorpay_signature = signature
        db_request.status = "paid" # Status moves to 'paid' after successful payment
        db.commit()
        db.refresh(db_request)
    return db_request