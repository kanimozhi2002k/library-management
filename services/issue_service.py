from database.db import SessionLocal
from models.issue_model import IssueBook
from models.book_model import Book
from datetime import datetime,timedelta
from fastapi import HTTPException
from models.user_model import User
from models.queue_model import BookQueue
from datetime import datetime,timedelta
from utils.logger import create_log
from services.behavior_service import track_behavior

MAX_BOOKS_PER_USER = 3

def issue_book_service(data, db, current_user):
    
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    book = db.query(Book).filter(Book.id == data.book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # 🔥 ✅ ADD THIS BLOCK (UNPAID FINE CHECK)
    unpaid = db.query(IssueBook).filter(
        IssueBook.user_id == data.user_id,
        IssueBook.fine_paid == False,
        IssueBook.fine_amount > 0
    ).first()

    if unpaid:
        raise HTTPException(
            status_code=400,
            detail=f"Pending fine ₹{unpaid.fine_amount}. Please pay before borrowing new books"
        )

    # 🔥 existing logic continues
    active_books = db.query(IssueBook).filter(
        IssueBook.user_id == data.user_id,
        IssueBook.return_date == None
    ).count()

    if active_books >= MAX_BOOKS_PER_USER:
        raise HTTPException(
            status_code=400,
            detail="Maximum 3 books allowed per user"
        )

    existing = db.query(IssueBook).filter(
        IssueBook.user_id == data.user_id,
        IssueBook.book_id == data.book_id,
        IssueBook.return_date == None
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Book already issued and not returned"
        )

    if book.quantity <= 0:

        already_in_queue = db.query(BookQueue).filter(
            BookQueue.user_id == data.user_id,
            BookQueue.book_id == data.book_id
        ).first()

        if already_in_queue:
            raise HTTPException(
                status_code=400,
                detail="Already in queue for this book"
            )

        queue = BookQueue(
            book_id=data.book_id,
            user_id=data.user_id
        )

        db.add(queue)
        db.commit()

        return {
            "msg": "Book not available, added to queue"
        }

    issue = IssueBook(
        user_id=data.user_id,
        book_id=data.book_id,
        issue_date=datetime.utcnow(),
        due_date=datetime.utcnow() + timedelta(days=7)
    )

    book.quantity -= 1

    db.add(issue)
    db.commit()
    db.refresh(issue)

    track_behavior(db, current_user.id, book, "ISSUE")

    create_log(
        db,
        current_user.id,
        "ISSUE_BOOK",
        f"{current_user.role} issued book {data.book_id} to user {data.user_id}"
    )

    return {
        "issue_id": issue.id,
        "due_date": issue.due_date
    }

def get_user_books(user_id: int):
    db = SessionLocal()
    try:
        results = db.query(IssueBook, Book).join(
            Book, IssueBook.book_id == Book.id
        ).filter(
            IssueBook.user_id == user_id
        ).all()

        return [
            {
                "book_title": book.title,
                "status": "Returned" if issue.return_date else "Not Returned"
            }
            for issue, book in results
        ]

    finally:
        db.close()  


def return_book_service(data, db, current_user):

    issue = db.query(IssueBook).filter(
        IssueBook.id == data.issue_id
    ).first()

    if not issue:
        raise HTTPException(status_code=404, detail="Issue not found")

    if issue.return_date:
        raise HTTPException(status_code=400, detail="Already returned")
    
    # ✅ SET RETURN DATE
    return_date = datetime.utcnow()
    issue.return_date = return_date

    book = db.query(Book).filter(Book.id == issue.book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    book.quantity += 1

    # 🔥 ✅ FIXED FINE LOGIC
    fine_per_day = 5
    fine = 0

    if issue.due_date and return_date > issue.due_date:
        days_late = (return_date - issue.due_date).days
        fine = days_late * fine_per_day

        issue.fine_amount = fine
        issue.fine_paid = False
    else:
        issue.fine_amount = 0
        issue.fine_paid = True

    # 🔥 REMOVE OLD FIELD (important)
    # issue.fine = fine  ❌ (don't use this anymore)

    # ✅ QUEUE LOGIC (unchanged)
    next_user = db.query(BookQueue).filter(
        BookQueue.book_id == book.id
    ).order_by(BookQueue.created_at).first()

    if next_user:
    
        new_issue = IssueBook(
            user_id=next_user.user_id,
            book_id=book.id,
            issue_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=7)
        )

        db.add(new_issue)

        db.delete(next_user)

        book.quantity -= 1

    db.commit()
    db.refresh(issue)

    create_log(
        db,
        current_user.id,
        "RETURN_BOOK",
        f"{current_user.role} returned book {issue.book_id}"
    )

    return {
        "issue_id": issue.id,
        "returned_on": return_date,
        "fine_amount": issue.fine_amount,
        "fine_paid": issue.fine_paid
    }

def get_history_service(user_id: int):
    db = SessionLocal()

    try:
        history = db.query(IssueBook).filter(IssueBook.user_id == user_id).all()

        if not history:
            raise HTTPException(
                status_code=404,
                detail=f"No issue history found for user_id {user_id}"
            )

        return history

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()        