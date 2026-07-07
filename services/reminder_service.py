from database.db import SessionLocal
from models.issue_model import IssueBook
from models.user_model import User
from datetime import datetime, timedelta
from utils.email import send_email

def send_due_reminders():
    db = SessionLocal()

    try:

        tomorrow = datetime.utcnow() + timedelta(minutes=1)

        issues = db.query(IssueBook).filter(
            IssueBook.return_date == None,
            IssueBook.due_date <= tomorrow
        ).all()

        for issue in issues:
            user = db.query(User).filter(User.id == issue.user_id).first()

            if user:
                send_email(
                    user.email,
                    "Book Return Reminder",
                    f"Hi {user.username},\n\nYour book is due on {issue.due_date}.\nPlease return it on time."
                )

    finally:
        db.close()