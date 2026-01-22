from sqlalchemy.orm import Session, joinedload

from . import models, schemas
from datetime import datetime


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def get_user_by_student_id(db: Session, student_id: str):
    return db.query(models.User).filter(models.User.student_id == student_id).first()


def create_user(db: Session, user: schemas.UserCreate, hashed_password: str):
    db_user = models.User(
        email=user.email,
        student_id=user.student_id,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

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
        # Check if any parent field changed to invalidate signature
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
    db_request = models.OutingRequest(**request.dict(), user_id=user_id)
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    return db_request

def get_user_outing_requests(db: Session, user_id: int):
    return db.query(models.OutingRequest).filter(models.OutingRequest.user_id == user_id).all()

def get_outing_request_by_id(db: Session, request_id: int, user_id: int):
    return (
        db.query(models.OutingRequest)
        .options(joinedload(models.OutingRequest.owner).joinedload(models.User.student_profile))
        .options(joinedload(models.OutingRequest.owner).joinedload(models.User.parent_profile))
        .filter(models.OutingRequest.id == request_id, models.OutingRequest.user_id == user_id)
        .first()
    )
