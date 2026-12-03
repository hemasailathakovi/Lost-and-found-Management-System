import os
import random
import time
import requests
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.exceptions import BadRequestException

# In-memory OTP storage: {email: {"otp": str, "expiry": float, "created_at": float}}
_otp_store: Dict[str, Dict[str, Any]] = {}

OTP_EXPIRATION_SECONDS = 300  # 5 minutes


def get_resend_api_key() -> str:
    key = settings.resend_api_key or os.getenv("RESEND_API_KEY", "")
    if not key or key.strip() == "":
        raise BadRequestException("Resend API key is not configured on server.")
    return key.strip()


def send_registration_otp(email: str) -> str:
    """
    Generates a 6-digit OTP, stores it with expiry, and sends it to user's email via Resend.
    """
    normalized_email = email.strip().lower()
    api_key = get_resend_api_key()

    # Generate 6-digit OTP
    otp = str(random.randint(100000, 999999))
    expiry = time.time() + OTP_EXPIRATION_SECONDS

    # Store OTP
    _otp_store[normalized_email] = {
        "otp": otp,
        "expiry": expiry,
        "created_at": time.time()
    }

    # Email HTML body
    email_data = {
        "from": "Findora <onboarding@resend.dev>",
        "to": [normalized_email],
        "subject": "Findora - Registration Verification OTP",
        "html": f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                    background-color: #f4f6fa;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 500px;
                    margin: 0 auto;
                    background-color: #ffffff;
                    border-radius: 12px;
                    padding: 36px;
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
                }}
                .header {{
                    text-align: center;
                    margin-bottom: 24px;
                }}
                .logo {{
                    font-size: 26px;
                    font-weight: 800;
                    color: #e94560;
                    letter-spacing: -0.5px;
                }}
                .tagline {{
                    color: #718096;
                    font-size: 13px;
                    margin-top: 4px;
                }}
                .otp-box {{
                    background: linear-gradient(135deg, #f7f9fc 0%, #edf2f7 100%);
                    border: 2px dashed #cbd5e0;
                    border-radius: 10px;
                    text-align: center;
                    padding: 20px;
                    margin: 24px 0;
                }}
                .otp-code {{
                    font-size: 36px;
                    font-weight: 800;
                    letter-spacing: 8px;
                    color: #1a202c;
                    font-family: 'Courier New', monospace;
                }}
                .info {{
                    font-size: 14px;
                    color: #4a5568;
                    line-height: 1.6;
                    margin-bottom: 16px;
                }}
                .warning {{
                    font-size: 12px;
                    color: #a0aec0;
                    margin-top: 24px;
                    border-top: 1px solid #e2e8f0;
                    padding-top: 16px;
                    text-align: center;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <div class="logo">Findora</div>
                    <div class="tagline">AI-Powered Lost & Found Portal</div>
                </div>
                
                <p class="info">Hello,</p>
                <p class="info">
                    Thank you for signing up on <strong>Findora</strong>. Please use the following 6-digit One-Time Password (OTP) to complete your account registration:
                </p>
                
                <div class="otp-box">
                    <div class="otp-code">{otp}</div>
                </div>
                
                <p class="info" style="text-align: center; color: #e53e3e; font-weight: 600; font-size: 13px;">
                    This verification code will expire in 5 minutes.
                </p>
                
                <div class="warning">
                    If you did not attempt to register on Findora, please ignore this email.
                </div>
            </div>
        </body>
        </html>
        """
    }

    try:
        response = requests.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json=email_data,
            timeout=10
        )
        if response.status_code >= 400:
            err_msg = response.text
            print(f"[EmailService Error] Resend API error: {err_msg}")
            raise BadRequestException(f"Failed to send email OTP: {err_msg}")
    except requests.exceptions.RequestException as e:
        print(f"[EmailService Error] Connection error: {str(e)}")
        raise BadRequestException(f"Unable to connect to email provider: {str(e)}")

    return otp


def verify_registration_otp(email: str, entered_otp: str) -> bool:
    """
    Verifies that the OTP exists, is not expired, and matches.
    Clears the OTP if verified.
    """
    normalized_email = email.strip().lower()
    clean_otp = entered_otp.strip()

    if normalized_email not in _otp_store:
        raise BadRequestException("No active OTP found for this email. Please request a new OTP.")

    saved_data = _otp_store[normalized_email]

    if time.time() > saved_data["expiry"]:
        del _otp_store[normalized_email]
        raise BadRequestException("OTP has expired. Please request a new OTP.")

    if saved_data["otp"] != clean_otp:
        raise BadRequestException("Invalid OTP code. Please check and try again.")

    # Remove OTP on success
    del _otp_store[normalized_email]
    return True
