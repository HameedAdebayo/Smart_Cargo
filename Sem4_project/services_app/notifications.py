import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def notify_users(user_id, user_email, message):
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    sender_email = "chidubemigwe449@gmail.com"  # Replace with your email
    sender_password = "cnldjrkkbusoivhn"  # Replace with the generated App Password

    subject = "Notification for User"
    body = f"Hello User {user_id},\n\n{message}"


    try:
        msg = MIMEMultipart()
        msg["From"] = sender_email
        msg["To"] = user_email
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, user_email, msg.as_string())

        print(f"Email sent to {user_email}")
        return "Notification email sent successfully."
    except Exception as e:
        print(f"Failed to send email: {e}")
        return f"Failed to send email: {e}"

# Test
# notify_users("1234567", "ndianaobot22@gmail.com")
