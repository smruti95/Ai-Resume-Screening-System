"""
Email service for notifications
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings

class EmailService:
    """Send emails for notifications"""
    
    @staticmethod
    def _send_email(to_email: str, subject: str, body: str) -> bool:
        """Helper to send email via SMTP"""
        if not settings.SMTP_SERVER or not settings.EMAIL_FROM:
            print(f"SMTP not configured. Email to {to_email} with subject '{subject}' not sent.")
            print(f"Body: {body}")
            return False
            
        try:
            msg = MIMEMultipart()
            msg['From'] = settings.EMAIL_FROM
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
                server.starttls()
                # If we had a password in settings, we'd login here
                # server.login(settings.EMAIL_USER, settings.EMAIL_PASSWORD)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Error sending email: {e}")
            return False

    @staticmethod
    def send_match_notification(candidate_email: str, job_title: str) -> bool:
        """Send match notification to candidate"""
        subject = f"Exciting Opportunity: {job_title}"
        body = f"Hello,\n\nYour profile has been matched with the position: {job_title}.\n\nPlease check your dashboard for more details."
        return EmailService._send_email(candidate_email, subject, body)
    
    @staticmethod
    def send_application_status(candidate_email: str, status: str) -> bool:
        """Send application status update"""
        subject = "Application Status Update"
        body = f"Hello,\n\nYour application status has been updated to: {status}."
        return EmailService._send_email(candidate_email, subject, body)
    
    @staticmethod
    def send_recruiter_notification(recruiter_email: str, job_title: str, match_count: int) -> bool:
        """Send matching candidates list to recruiter"""
        subject = f"New Matches for {job_title}"
        body = f"Hello,\n\nYou have {match_count} new candidates matching the job description for {job_title}."
        return EmailService._send_email(recruiter_email, subject, body)

    @staticmethod
    def send_password_reset_email(email: str, reset_token: str) -> bool:
        """Send password reset email"""
        subject = "Password Reset Request"
        # In a real app, this would be a link to your frontend
        reset_link = f"http://localhost:3000/reset-password?token={reset_token}"
        body = f"Hello,\n\nYou requested a password reset. Please use the link below to reset your password:\n\n{reset_link}\n\nIf you did not request this, please ignore this email."
        return EmailService._send_email(email, subject, body)
