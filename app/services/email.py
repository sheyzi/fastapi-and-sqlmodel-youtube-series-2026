from fastapi_mail import FastMail, MessageSchema, ConnectionConfig, MessageType

from app.core.config import settings


conf = ConnectionConfig(
    MAIL_USERNAME=settings.mail_username,
    MAIL_PASSWORD=settings.mail_password,
    MAIL_FROM=settings.mail_from,
    MAIL_FROM_NAME=settings.mail_from_name,
    MAIL_PORT=settings.mail_port,
    MAIL_SERVER=settings.mail_host,
    MAIL_SSL_TLS=False,
    MAIL_STARTTLS=True,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=False
)



async def send_email(subject: str, recipient: str, body: str):
    """
    Send an email using FastMail.
    """
    message = MessageSchema(
        subject=subject,
        recipients=[recipient],
        body=body,
        subtype=MessageType.html
    )

    fm = FastMail(conf)
    await fm.send_message(message)
    


async def send_password_reset_email(recipient: str, otp: str):
    """
    Send a password reset email with the provided OTP.
    """
    subject = "Password Reset Request"
    body = f"""
    <div style="font-family: Arial, sans-serif; padding: 20px; max-width: 600px; margin: auto; border: 1px solid #e5e7eb; border-radius: 10px;">
        <h2 style="color: #111827;">Password Reset Request</h2>
        <p style="color: #4b5563; font-size: 16px;">Hello!</p>
        <p style="color: #4b5563; font-size: 16px;">You requested a password reset. Your 6-digit OTP code is:</p>
        
        <div style="background-color: #f3f4f6; padding: 15px; text-align: center; border-radius: 8px; margin: 20px 0;">
            <h1 style="color: #4F46E5; letter-spacing: 8px; margin: 0;">{otp}</h1>
        </div>
        
        <p style="color: #6b7280; font-size: 14px;">This code will expire in 10 minutes. If you did not request this, please ignore this email.</p>
    </div>
    """

    await send_email(subject, recipient, body)