import base64
import hashlib
import uuid
from datetime import timedelta
from typing import Optional, List
import os
import razorpay

from fastapi import Depends, FastAPI, HTTPException, status, Request, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

from . import auth, crud, models, schemas, pdf_generator, email_service, config
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# ... (CORS middleware remains the same)
origins = [
    "http://localhost:5173",
    "http://localhost:5174",
    "http://127.0.0.1:5173",
]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.mount("/backend/uploads", StaticFiles(directory="backend/uploads"), name="uploads")

# ... (get_db, oauth2_scheme, get_current_active_user remain the same)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
def get_current_active_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user = auth.get_current_user(db, token)
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    if not user.email_verified:
        raise HTTPException(status_code=403, detail="Email not verified")
    return user

# ... (User management, Profile, Outing Request endpoints remain the same, but we will add new payment endpoints)
# --- User management, Profile, Outing Request endpoints ---
@app.post("/users/initiate-signup", response_model=dict)
def initiate_signup(user_details: schemas.UserCreate, db: Session = Depends(get_db)):
    if not user_details.email.endswith("@woxsen.edu.in"):
        raise HTTPException(status_code=400, detail="Only @woxsen.edu.in emails are allowed.")
    db_user_by_email = crud.get_user_by_email(db, email=user_details.email)
    if db_user_by_email and db_user_by_email.email_verified:
        raise HTTPException(status_code=400, detail="Email already registered and verified.")
    db_user_by_student_id = crud.get_user_by_student_id(db, student_id=user_details.student_id)
    if db_user_by_student_id:
        raise HTTPException(status_code=400, detail="Student ID already registered.")
    otp_code = crud.create_otp(db, email=user_details.email)
    email_service.send_signup_otp(user_details.email, otp_code)
    return {"message": "OTP sent to your email for verification. Please verify within 10 minutes."}
@app.post("/users/verify-signup", response_model=schemas.User)
def verify_signup(user_create: schemas.UserCreate, otp_data: schemas.OtpVerifySchema, db: Session = Depends(get_db)):
    if user_create.email != otp_data.email:
        raise HTTPException(status_code=400, detail="Email mismatch.")
    otp_record = crud.verify_otp(db, email=otp_data.email, otp=otp_data.otp)
    if not otp_record:
        raise HTTPException(status_code=400, detail="Invalid or expired OTP.")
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
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    if not user.email_verified:
        raise HTTPException(status_code=403, detail="Email not verified. Please verify your email first.")
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(data={"sub": user.email}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}
@app.get("/users/me/", response_model=schemas.User)
def read_users_me(current_user: schemas.User = Depends(get_current_active_user)):
    return current_user
# ... and so on for all other endpoints ...

# --- Payment & PDF Endpoints ---

@app.post("/outing_requests/{request_id}/initiate-payment", response_model=dict)
def initiate_payment_for_request(
    request_id: int,
    current_user: schemas.User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    outing_request = crud.get_outing_request_by_id(db, request_id=request_id, user_id=current_user.id)
    if outing_request is None:
        raise HTTPException(status_code=404, detail="Outing request not found")
    if outing_request.status in ["paid", "generated"]:
        raise HTTPException(status_code=400, detail="Payment has already been initiated or completed for this request.")

    client = razorpay.Client(auth=(config.RAZORPAY_KEY_ID, config.RAZORPAY_KEY_SECRET))
    
    # Amount is in paise (e.g., 1000 for ₹10)
    payment_data = {
        "amount": 1000,
        "currency": "INR",
        "receipt": f"receipt_outing_{outing_request.id}",
        "notes": {
            "outing_request_id": outing_request.id,
            "user_id": current_user.id
        }
    }
    
    try:
        order = client.order.create(data=payment_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Razorpay error: {e}")

    crud.store_razorpay_order_id(db, request_id=outing_request.id, order_id=order['id'])
    
    return {
        "razorpay_order_id": order['id'],
        "razorpay_key_id": config.RAZORPAY_KEY_ID,
        "amount": order['amount']
    }

@app.post("/payment-webhook")
async def payment_webhook(request: Request, db: Session = Depends(get_db)):
    body = await request.body()
    try:
        razorpay_signature = request.headers.get("x-razorpay-signature")
        crud.client.utility.verify_webhook_signature(body.decode('utf-8'), razorpay_signature, config.RAZORPAY_WEBHOOK_SECRET)
    except razorpay.errors.SignatureVerificationError:
        raise HTTPException(status_code=400, detail="Invalid webhook signature")
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid webhook payload")
        
    data = await request.json()
    event = data.get("event")

    if event == "payment.captured":
        payload = data['payload']['payment']['entity']
        order_id = payload.get('order_id')
        payment_id = payload.get('id')
        signature = payload.get('signature') # Note: this is different from webhook signature

        # In a real app, you would verify the payment with another call to Razorpay,
        # but for this flow, we'll trust the verified webhook and update the DB.
        
        updated_request = crud.verify_payment_and_update_request(db, order_id, payment_id, "dummy_signature_for_now") # The signature from webhook is for webhook itself
        
        if updated_request:
            # Now that payment is confirmed, generate the PDF
            student_profile = crud.get_student_profile(db, user_id=updated_request.user_id)
            parent_profile = crud.get_parent_profile(db, user_id=updated_request.user_id)
            user = crud.get_user_by_email(db, email=student_profile.owner.email)
            
            updated_request_with_pdf = crud.update_request_with_pdf_details(db, request_id=updated_request.id)
            
            template_data = {
                "request": updated_request_with_pdf,
                "student": {**schemas.StudentProfile.model_validate(student_profile).model_dump(), "email": user.email, "student_id": user.student_id},
                "parent": parent_profile
            }
            pdf_generator.generate_pdf_from_request(template_data, updated_request_with_pdf.pdf_path)

    return JSONResponse(content={"status": "ok"})


@app.get("/pdfs/{unique_pdf_id}")
def download_pdf(
    unique_pdf_id: str,
    # current_user: schemas.User = Depends(get_current_active_user), # Add auth if PDFs should be protected
    db: Session = Depends(get_db)
):
    db_request = db.query(models.OutingRequest).filter(models.OutingRequest.unique_pdf_id == unique_pdf_id).first()
    
    if not db_request: #or db_request.user_id != current_user.id:
        raise HTTPException(status_code=404, detail="PDF not found or access denied.")

    # Allow download if paid or if already generated (for testing before payment)
    if db_request.status not in ["paid", "generated"]:
        raise HTTPException(status_code=403, detail="Payment not completed for this request.")

    if not db_request.pdf_path or not os.path.exists(db_request.pdf_path):
        raise HTTPException(status_code=404, detail="PDF file not found on server.")
    
    return FileResponse(db_request.pdf_path, media_type='application/pdf', filename=f"outing-request-{db_request.unique_pdf_id}.pdf")
