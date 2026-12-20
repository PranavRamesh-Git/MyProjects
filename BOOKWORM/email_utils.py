import os
import smtplib
from dotenv import load_dotenv



from email.message import EmailMessage

load_dotenv()
def send_reset_email(to_email,reset_link):
    message = EmailMessage()
    message["From"] = os.environ["MAIL_FROM"]
    message["To"] = to_email
    message["Subject"] = "BOOKWORM - RESET PASSWORD"

    message.set_content(
        f"""Hello,

        We received a request to reset your BOOKWORM password.

        Click the link below to create a new password:

        {reset_link}

        This link expires in 15 minutes and can only be used once.

        If you did not request this change, you can ignore this email.

        Bookworm Team
        """        
    )

    with smtplib.SMTP_SSL(os.environ["SMTP_HOST"],int(os.environ.get("SMTP_PORT","465")),timeout=10) as smtp:
        smtp.login(os.environ["SMTP_USERNAME"],os.environ["SMTP_PASSWORD"])
        smtp.send_message(message)

