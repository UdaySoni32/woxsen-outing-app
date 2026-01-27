# backend/email_service.py

def send_signup_otp(email: str, otp: str):
    """
    Mocks sending a signup verification OTP email.
    In a real application, this would use a service like SendGrid, Mailgun, or SMTP.
    """
    print("--- MOCK EMAIL SERVICE ---")
    print(f"To: {email}")
    print("From: no-reply@woxsen-outing.app")
    print("Subject: Verify Your Email Address")
    print("\n")
    print(f"Hello,")
    print(f"Thank you for signing up. Please use the following One-Time Password (OTP) to verify your email address:")
    print(f"\nYour OTP is: {otp}\n")
    print("This OTP is valid for 10 minutes.")
    print("--------------------------")

def send_password_reset_otp(email: str, otp: str):
    """
    Mocks sending a password reset OTP email.
    """
    print("--- MOCK EMAIL SERVICE ---")
    print(f"To: {email}")
    print("From: no-reply@woxsen-outing.app")
    print("Subject: Your Password Reset OTP")
    print("\n")
    print(f"Hello,")
    print(f"A request was made to reset your password. Please use the following One-Time Password (OTP):")
    print(f"\nYour OTP is: {otp}\n")
    print("This OTP is valid for 10 minutes.")
    print("If you did not request a password reset, please ignore this email.")
    print("--------------------------")
