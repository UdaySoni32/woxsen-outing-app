import base64
import hashlib
import uuid
from datetime import timedelta
from typing import Optional, List
import os

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from . import auth, crud, models, schemas, pdf_generator, email_service # Added email_service
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS Middleware
origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files for uploads
app.mount("/backend/uploads", StaticFiles(directory="backend/uploads"), name="uploads")


# Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

def get_current_active_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    user = auth.get_current_user(db, token)
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    if not user.email_verified: # Added email verification check
        raise HTTPException(status_code=403, detail="Email not verified")
    return user

# --- OTP and User Management Endpoints ---

@app.post("/users/initiate-signup", response_model=dict) # Changed endpoint name and response
def initiate_signup(user_details: schemas.UserCreate, db: Session = Depends(get_db)):
    # Validate email domain
    if not user_details.email.endswith("@woxsen.edu.in"):
        raise HTTPException(status_code=400, detail="Only @woxsen.edu.in emails are allowed.")
    
    # Check if email is already registered
    db_user_by_email = crud.get_user_by_email(db, email=user_details.email)
    if db_user_by_email:
        if db_user_by_email.email_verified: # If already verified, can't signup again
            raise HTTPException(status_code=400, detail="Email already registered and verified.")
        else: # If not verified, resend OTP
            otp_code = crud.create_otp(db, email=user_details.email)
            email_service.send_signup_otp(user_details.email, otp_code)
            return {"message": "Email already registered but not verified. New OTP sent."}

    # Check for student ID existence
    db_user_by_student_id = crud.get_user_by_student_id(db, student_id=user_details.student_id)
    if db_user_by_student_id:
        raise HTTPException(status_code=400, detail="Student ID already registered.")

    # Store user details temporarily with OTP
    # For a real app, this would be a temporary table or cache.
    # For simplicity, we'll store in the OTP table for now.
    # This also means user details are re-sent with OTP verification.

    otp_code = crud.create_otp(db, email=user_details.email)
    email_service.send_signup_otp(user_details.email, otp_code)

    return {"message": "OTP sent to your email for verification. Please verify within 10 minutes."}


@app.post("/users/verify-signup", response_model=schemas.User)
def verify_signup(user_create: schemas.UserCreate, otp_data: schemas.OtpVerifySchema, db: Session = Depends(get_db)):
    if user_create.email != otp_data.email:
        raise HTTPException(status_code=400, detail="Email mismatch.")
    
    # Verify OTP
    otp_record = crud.verify_otp(db, email=otp_data.email, otp=otp_data.otp)
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP.")
    
    # Check if email is already registered (again, after OTP verified)
    db_user_by_email = crud.get_user_by_email(db, email=otp_data.email)
    if db_user_by_email:
        if db_user_by_email.email_verified:
            crud.mark_otp_as_used(db, otp_record)
            raise HTTPException(status_code=400, detail="Email already registered and verified.")
        else: # User exists but not verified, update details and mark as verified
            db_user_by_email.hashed_password = auth.get_password_hash(user_create.password)
            db_user_by_email.student_id = user_create.student_id # Update student ID in case it changed
            db_user_by_email.email_verified = True
            db.commit()
            crud.mark_otp_as_used(db, otp_record)
            return db_user_by_email
            
    # Check for student ID existence before creating new user
    db_user_by_student_id = crud.get_user_by_student_id(db, student_id=user_create.student_id)
    if db_user_by_student_id:
        raise HTTPException(status_code=400, detail="Student ID already registered.")

    hashed_password = auth.get_password_hash(user_create.password)
    new_user = crud.create_user(db=db, user=user_create, hashed_password=hashed_password)
    crud.mark_otp_as_used(db, otp_record)
    return new_user


@app.post("/password/forgot", response_model=dict)
def forgot_password(email_data: schemas.EmailSchema, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=email_data.email)
    if not user:
        raise HTTPException(status_code=404, detail="Email not found.")
    
    otp_code = crud.create_otp(db, email=email_data.email)
    email_service.send_password_reset_otp(email_data.email, otp_code)
    return {"message": "Password reset OTP sent to your email."}


@app.post("/password/reset", response_model=dict)
def reset_password(reset_data: schemas.PasswordResetSchema, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=reset_data.email)
    if not user:
        raise HTTPException(status_code=404, detail="Email not found.")
    
    otp_record = crud.verify_otp(db, email=reset_data.email, otp=reset_data.otp)
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP.")
    
    crud.set_user_password(db, user, reset_data.new_password)
    crud.mark_otp_as_used(db, otp_record)
    return {"message": "Password has been reset successfully."}


@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.email_verified: # Added email verification check for login
        raise HTTPException(status_code=403, detail="Email not verified. Please verify your email first.")
        
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me/", response_model=schemas.User)
def read_users_me(current_user: schemas.User = Depends(get_current_active_user)):
    return current_user


# ... (Student and Parent profile endpoints remain the same)
@app.post("/student_profile/", response_model=schemas.StudentProfile)
def create_student_profile_for_current_user(student_profile: schemas.StudentProfileCreate, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_student_profile = crud.get_student_profile(db, user_id=current_user.id)
    if db_student_profile:
        raise HTTPException(status_code=400, detail="Student profile already exists for this user")
    existing_profile_with_mobile = db.query(models.StudentProfile).filter(models.StudentProfile.mobile == student_profile.mobile).first()
    if existing_profile_with_mobile:
        raise HTTPException(status_code=400, detail="Mobile number already registered by another student")
    return crud.create_student_profile(db=db, student_profile=student_profile, user_id=current_user.id)

@app.get("/student_profile/me/", response_model=schemas.StudentProfile)
def read_student_profile_for_current_user(current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_student_profile = crud.get_student_profile(db, user_id=current_user.id)
    if db_student_profile is None:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return db_student_profile

@app.put("/student_profile/me/", response_model=schemas.StudentProfile)
def update_student_profile_for_current_user(student_profile: schemas.StudentProfileCreate, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_student_profile = crud.get_student_profile(db, user_id=current_user.id)
    if db_student_profile is None:
        raise HTTPException(status_code=404, detail="Student profile not found, create one first")
    if student_profile.mobile != db_student_profile.mobile:
        existing_profile_with_mobile = db.query(models.StudentProfile).filter(models.StudentProfile.mobile == student_profile.mobile).first()
        if existing_profile_with_mobile and existing_profile_with_mobile.user_id != current_user.id:
            raise HTTPException(status_code=400, detail="Mobile number already registered by another student")
    return crud.update_student_profile(db=db, user_id=current_user.id, student_profile=student_profile)

@app.post("/parent_profile/", response_model=schemas.ParentProfile)
def create_parent_profile_for_current_user(parent_profile: schemas.ParentProfileCreate, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile:
        raise HTTPException(status_code=400, detail="Parent profile already exists for this user")
    return crud.create_parent_profile(db=db, parent_profile=parent_profile, user_id=current_user.id)

@app.get("/parent_profile/me/", response_model=schemas.ParentProfile)
def read_parent_profile_for_current_user(current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile is None:
        raise HTTPException(status_code=404, detail="Parent profile not found")
    return db_parent_profile

@app.put("/parent_profile/me/", response_model=schemas.ParentProfile)
def update_parent_profile_for_current_user(parent_profile: schemas.ParentProfileCreate, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile is None:
        raise HTTPException(status_code=404, detail="Parent profile not found, create one first")
    return crud.update_parent_profile(db=db, user_id=current_user.id, parent_profile=parent_profile)

@app.post("/parent_profile/signature", response_model=schemas.ParentProfile)
def upload_signature_for_current_user(signature_data: schemas.SignatureCreate, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile is None:
        raise HTTPException(status_code=404, detail="Parent profile not found, create one first")
    try:
        header, encoded = signature_data.signature_base64.split(",", 1)
        image_data = base64.b64decode(encoded)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Invalid base64 string for signature")
    file_extension = ".png"
    filename = f"{uuid.uuid4()}{file_extension}"
    file_path = f"backend/uploads/{filename}"
    with open(file_path, "wb") as f:
        f.write(image_data)
    sha256_hash = hashlib.sha256()
    with open(file_path,"rb") as f:
        for byte_block in iter(lambda: f.read(4096),b""):
            sha256_hash.update(byte_block)
    signature_record = {"signature_png_path": file_path, "signature_hash": sha256_hash.hexdigest(), "consent_text": signature_data.consent_text}
    return crud.record_parent_signature(db=db, user_id=current_user.id, signature_data=signature_record)

@app.post("/outing_requests/", response_model=schemas.OutingRequest)
def create_outing_request_for_current_user(outing_request: schemas.OutingRequestCreate, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    if not crud.get_student_profile(db, user_id=current_user.id):
        raise HTTPException(status_code=400, detail="Student profile required before creating an outing request")
    parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if not parent_profile:
        raise HTTPException(status_code=400, detail="Parent profile required before creating an outing request")
    if not parent_profile.signature_png_path:
        raise HTTPException(status_code=400, detail="Parent signature required before creating an outing request")
    return crud.create_outing_request(db=db, request=outing_request, user_id=current_user.id)

@app.get("/outing_requests/me/", response_model=List[schemas.OutingRequest])
def read_all_user_outing_requests(current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    return crud.get_user_outing_requests(db, user_id=current_user.id)

@app.get("/outing_requests/{request_id}", response_model=schemas.OutingRequest)
def read_user_outing_request_by_id(request_id: int, current_user: schemas.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    outing_request = crud.get_outing_request_by_id(db, request_id=request_id, user_id=current_user.id)
    if outing_request is None:
        raise HTTPException(status_code=404, detail="Outing request not found")
    outing_request.student_profile = crud.get_student_profile(db, user_id=current_user.id)
    outing_request.parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    return outing_request

# --- PDF Generation Endpoints ---
@app.post("/outing_requests/{request_id}/generate-pdf", response_model=schemas.OutingRequest)
def generate_outing_request_pdf(
    request_id: int,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    outing_request = crud.get_outing_request_by_id(db, request_id=request_id, user_id=current_user.id)
    if outing_request is None:
        raise HTTPException(status_code=404, detail="Outing request not found")
    if outing_request.status == "generated":
        raise HTTPException(status_code=400, detail="PDF has already been generated for this request.")

    student_profile = crud.get_student_profile(db, user_id=current_user.id)
    parent_profile = crud.get_parent_profile(db, user_id=current_user.id)

    if not student_profile or not parent_profile:
        raise HTTPException(status_code=400, detail="Student and/or Parent profile not found. Cannot generate PDF.")

    # Update DB with PDF details
    updated_request = crud.update_request_with_pdf_details(db, request_id=request_id)
    if not updated_request:
         raise HTTPException(status_code=500, detail="Failed to update request with PDF details")

    # Gather data for template
    template_data = {
        "request": updated_request,
        "student": {**schemas.StudentProfile.model_validate(student_profile).model_dump(), "email": current_user.email, "student_id": current_user.student_id},
        "parent": parent_profile
    }

    # Generate PDF
    pdf_generator.generate_pdf_from_request(template_data, updated_request.pdf_path)
    
    return updated_request

@app.get("/pdfs/{unique_pdf_id}")
def download_pdf(
    unique_pdf_id: str,
    db: Session = Depends(get_db)
):
    # This is an unprotected endpoint as per the logic that the PDF ID is unique and hard to guess.
    # In a real-world scenario, you might add authentication here as well.
    db_request = db.query(models.OutingRequest).filter(models.OutingRequest.unique_pdf_id == unique_pdf_id).first()
    if not db_request or not db_request.pdf_path or not os.path.exists(db_request.pdf_path):
        raise HTTPException(status_code=404, detail="PDF not found.")
    
    return FileResponse(db_request.pdf_path, media_type='application/pdf', filename=f"outing-request-{db_request.unique_pdf_id}.pdf")