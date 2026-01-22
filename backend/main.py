import base64
import hashlib
import uuid
from datetime import timedelta
from typing import Optional, List

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session, joinedload

from . import auth, crud, models, schemas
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

# Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# Dependency to get the current user for protected routes
def get_current_active_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
):
    user = auth.get_current_user(db, token)
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return user


@app.post("/users/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user_by_email = crud.get_user_by_email(db, email=user.email)
    if db_user_by_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_user_by_student_id = crud.get_user_by_student_id(db, student_id=user.student_id)
    if db_user_by_student_id:
        raise HTTPException(status_code=400, detail="Student ID already registered")

    hashed_password = auth.get_password_hash(user.password)
    return crud.create_user(db=db, user=user, hashed_password=hashed_password)


@app.post("/token", response_model=schemas.Token)
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/users/me/", response_model=schemas.User)
def read_users_me(current_user: schemas.User = Depends(get_current_active_user)):
    return current_user


# --- Student Profile Endpoints ---
@app.post("/student_profile/", response_model=schemas.StudentProfile)
def create_student_profile_for_current_user(
    student_profile: schemas.StudentProfileCreate,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_student_profile = crud.get_student_profile(db, user_id=current_user.id)
    if db_student_profile:
        raise HTTPException(status_code=400, detail="Student profile already exists for this user")
    
    existing_profile_with_mobile = db.query(models.StudentProfile).filter(
        models.StudentProfile.mobile == student_profile.mobile
    ).first()
    if existing_profile_with_mobile:
        raise HTTPException(status_code=400, detail="Mobile number already registered by another student")

    return crud.create_student_profile(db=db, student_profile=student_profile, user_id=current_user.id)


@app.get("/student_profile/me/", response_model=schemas.StudentProfile)
def read_student_profile_for_current_user(
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_student_profile = crud.get_student_profile(db, user_id=current_user.id)
    if db_student_profile is None:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return db_student_profile


@app.put("/student_profile/me/", response_model=schemas.StudentProfile)
def update_student_profile_for_current_user(
    student_profile: schemas.StudentProfileCreate,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_student_profile = crud.get_student_profile(db, user_id=current_user.id)
    if db_student_profile is None:
        raise HTTPException(status_code=404, detail="Student profile not found, create one first")
    
    if student_profile.mobile != db_student_profile.mobile:
        existing_profile_with_mobile = db.query(models.StudentProfile).filter(
            models.StudentProfile.mobile == student_profile.mobile
        ).first()
        if existing_profile_with_mobile and existing_profile_with_mobile.user_id != current_user.id:
            raise HTTPException(status_code=400, detail="Mobile number already registered by another student")

    return crud.update_student_profile(db=db, user_id=current_user.id, student_profile=student_profile)


# --- Parent Profile Endpoints ---
@app.post("/parent_profile/", response_model=schemas.ParentProfile)
def create_parent_profile_for_current_user(
    parent_profile: schemas.ParentProfileCreate,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile:
        raise HTTPException(status_code=400, detail="Parent profile already exists for this user")

    return crud.create_parent_profile(db=db, parent_profile=parent_profile, user_id=current_user.id)


@app.get("/parent_profile/me/", response_model=schemas.ParentProfile)
def read_parent_profile_for_current_user(
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile is None:
        raise HTTPException(status_code=404, detail="Parent profile not found")
    return db_parent_profile


@app.put("/parent_profile/me/", response_model=schemas.ParentProfile)
def update_parent_profile_for_current_user(
    parent_profile: schemas.ParentProfileCreate,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile is None:
        raise HTTPException(status_code=404, detail="Parent profile not found, create one first")
    
    return crud.update_parent_profile(db=db, user_id=current_user.id, parent_profile=parent_profile)


@app.post("/parent_profile/signature", response_model=schemas.ParentProfile)
def upload_signature_for_current_user(
    signature_data: schemas.SignatureCreate,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    db_parent_profile = crud.get_parent_profile(db, user_id=current_user.id)
    if db_parent_profile is None:
        raise HTTPException(status_code=404, detail="Parent profile not found, create one first")

    try:
        header, encoded = signature_data.signature_base64.split(",", 1)
        image_data = base64.b64decode(encoded)
    except (ValueError, TypeError):
        raise HTTPException(status_code=400, detail="Invalid base64 string for signature")

    file_extension = ".png" # Assuming PNG from canvas
    filename = f"{uuid.uuid4()}{file_extension}"
    file_path = f"backend/uploads/{filename}" # Corrected path

    with open(file_path, "wb") as f:
        f.write(image_data)

    sha256_hash = hashlib.sha256()
    with open(file_path,"rb") as f:
        for byte_block in iter(lambda: f.read(4096),b""):
            sha256_hash.update(byte_block)
    
    signature_record = {
        "signature_png_path": file_path,
        "signature_hash": sha256_hash.hexdigest(),
        "consent_text": signature_data.consent_text,
    }

    return crud.record_parent_signature(db=db, user_id=current_user.id, signature_data=signature_record)


# --- Outing Request Endpoints ---
@app.post("/outing_requests/", response_model=schemas.OutingRequest)
def create_outing_request_for_current_user(
    outing_request: schemas.OutingRequestCreate,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    # Ensure student and parent profiles exist before creating an outing request
    if not crud.get_student_profile(db, user_id=current_user.id):
        raise HTTPException(status_code=400, detail="Student profile required before creating an outing request")
    if not crud.get_parent_profile(db, user_id=current_user.id):
        raise HTTPException(status_code=400, detail="Parent profile required before creating an outing request")

    return crud.create_outing_request(db=db, request=outing_request, user_id=current_user.id)

@app.get("/outing_requests/me/", response_model=List[schemas.OutingRequest])
def read_all_user_outing_requests(
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    outing_requests = crud.get_user_outing_requests(db, user_id=current_user.id)
    # Eager load related profiles for each request
    for req in outing_requests:
        req.student_profile = crud.get_student_profile(db, user_id=req.user_id)
        req.parent_profile = crud.get_parent_profile(db, user_id=req.user_id)
    return outing_requests


@app.get("/outing_requests/{request_id}", response_model=schemas.OutingRequest)
def read_user_outing_request_by_id(
    request_id: int,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
):
    outing_request = crud.get_outing_request_by_id(db, request_id=request_id, user_id=current_user.id)
    if outing_request is None:
        raise HTTPException(status_code=404, detail="Outing request not found")
    
    # Manually attach profiles since Joinedload in crud only loads them on the User relationship
    outing_request.student_profile = crud.get_student_profile(db, user_id=current_user.id)
    outing_request.parent_profile = crud.get_parent_profile(db, user_id=current_user.id)

    return outing_request