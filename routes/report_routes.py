from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

from database.db import get_db
from models.issue_model import IssueBook
from models.user_model import User
from models.book_model import Book
from models.queue_model import BookQueue
from utils.permissions import check_permission

router = APIRouter(prefix="/reports",tags=["Admin/Librarian"])

@router.get("/weekly-report")
def weekly_report(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_reports"))
):
    last_week = datetime.utcnow() - timedelta(days=7)
    
    books_issued = db.query(IssueBook).filter(
        IssueBook.issue_date >= last_week
    ).count()

    books_returned = db.query(IssueBook).filter(
        IssueBook.return_date != None,
        IssueBook.return_date >= last_week
    ).count()

    new_users = db.query(User).filter(
        User.created_at >= last_week
    ).count()

    total_fine = db.query(func.sum(IssueBook.fine)).filter(
        IssueBook.return_date != None,
        IssueBook.return_date >= last_week
    ).scalar() or 0

    top_book = db.query(
        IssueBook.book_id,
        func.count(IssueBook.book_id).label("count")
    ).filter(
        IssueBook.issue_date >= last_week
    ).group_by(IssueBook.book_id).order_by(
        func.count(IssueBook.book_id).desc()
    ).first()

    book_name = None
    if top_book:
        book = db.query(Book).filter(Book.id == top_book.book_id).first()
        if book:
            book_name = book.title

    active_users = db.query(IssueBook.user_id).filter(
        IssueBook.issue_date >= last_week
    ).distinct().count()

    queue_entries = db.query(BookQueue).filter(
        BookQueue.created_at >= last_week
    ).count()

    return {
        "books_issued": books_issued,
        "books_returned": books_returned,
        "new_users": new_users,
        "total_fine": total_fine,
        "most_borrowed_book": book_name,
        "active_users": active_users,
        "queue_entries": queue_entries
    }