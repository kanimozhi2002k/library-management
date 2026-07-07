from fastapi import APIRouter,HTTPException,Depends
from database.db import SessionLocal
from models.user_model import User
from models.issue_model import IssueBook
from models.book_model import Book
from schemas.issue_schema import IssueSchema, ReturnSchema
from utils.response import success_response
from database.db import get_db 
from sqlalchemy.orm import Session
from services.issue_service import (
    issue_book_service,
    return_book_service,
    get_history_service
)
from utils.permissions import check_permission
from utils.auth import get_current_user

router = APIRouter(prefix="/issues",tags=["Admin/Librarian"])

@router.post("/issue-book")
def issue_book(
    data: IssueSchema,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("issue"))
    ):
    try:
        result = issue_book_service(data, db,current_user)

        return success_response(
            "Book issued successfully",
            result
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@router.put("/return")
def return_book(
    data: ReturnSchema,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("return_book"))
):
    try:
        result = return_book_service(data, db,current_user)

        return success_response(
            "Book returned successfully",
            result
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/history/{user_id}")
def get_history(user_id: int, current_user = Depends(check_permission("view_history"))):
    try:
        result = get_history_service(user_id)

        return success_response(
            "User history fetched successfully",
            {"history": result}
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user-books/{user_id}")
def get_user_books(user_id: int,current_user = Depends(check_permission("view_user_books"))):
    db = SessionLocal()

    try:
        user = db.query(User).filter(User.id == user_id).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        issued_books = db.query(IssueBook).filter(
            IssueBook.user_id == user_id
        ).all()

        if not issued_books:
            return success_response(
                "No books issued for this user",
                {"books": []}
            )

        result = []

        for record in issued_books:
            book = db.query(Book).filter(
                Book.id == record.book_id
            ).first()

            result.append({
                "issue_id": record.id,
                "book_id": book.id,
                "title": book.title
                
            })

        return success_response(
            "User books fetched successfully",
            {"books": result}
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        db.close()

@router.delete("/delete/{issue_id}")
def delete_issue(
    issue_id: int,
    current_user = Depends(check_permission("manage_issue"))):
    db = SessionLocal()
    
    try:
        issue = db.query(IssueBook).filter(IssueBook.id == issue_id).first()

        if not issue:
            raise HTTPException(status_code=404, detail="Record not found")

        db.delete(issue)
        db.commit()

        return success_response(
            "Issue record deleted successfully",
            {"issue_id": issue_id}
        )

    except HTTPException as http_err:
        raise http_err

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

    finally:
        db.close()

@router.get("/latest-issued")
def latest_issued(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_issues"))
):
    return db.query(IssueBook).order_by(
        IssueBook.issue_date.desc()
    ).limit(5).all()

@router.get("/my-count")
def my_count(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    count = db.query(IssueBook).filter(
        IssueBook.user_id == current_user.id,
        IssueBook.return_date == None
    ).count()

    return {"issued_books": count}

@router.get("/my-books")
def my_books(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return db.query(IssueBook).filter(
        IssueBook.user_id == current_user.id,
        IssueBook.return_date == None
    ).all()        