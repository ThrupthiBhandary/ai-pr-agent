import smtplib
import os
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("EMAIL_ADDRESS")
PASSWORD = os.getenv("EMAIL_PASSWORD")


def send_merge_email(repo, pr_title, pr_url, merged_by):

    subject = "✅ AI Pull Request Merged"

    body = f"""
Hello,

Your AI-generated Pull Request has been merged.

Repository: {repo}

PR Title:
{pr_title}

Merged By:
{merged_by}

PR Link:
{pr_url}

This change was generated and reviewed by the AI PR Agent.

Regards,
AI PR Agent
"""

    msg = MIMEText(body)

    msg["Subject"] = subject
    msg["From"] = EMAIL
    msg["To"] = EMAIL

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(EMAIL, PASSWORD)
    server.sendmail(EMAIL, EMAIL, msg.as_string())
    server.quit()

    print("Merge email sent!")
