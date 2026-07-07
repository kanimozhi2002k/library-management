from fastapi import APIRouter, Depends, HTTPException,UploadFile,File
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User
from models.book_model import Book
from schemas.book_schema import BookCreate
from fastapi import UploadFile,File
from sqlalchemy import func
from utils.response import success_response
from utils.permissions import check_permission
import qrcode
import os
from models.log_model import ActivityLog
from services.behavior_service import track_behavior
from utils.auth import get_current_user
from fastapi import Depends
from translations.messages import messages

router = APIRouter(prefix="/books",tags=["Admin/Librarian"])

@router.post("/generate-qr/{book_id}")
def generate_qr(book_id: int, db: Session = Depends(get_db),current_user = Depends(check_permission("generate_qr"))):

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    qr_data = f"http://127.0.0.1:8000/books/{book_id}"

    img = qrcode.make(qr_data)

    os.makedirs("uploads/qr", exist_ok=True)
    file_path = f"uploads/qr/book_{book_id}.png"

    img.save(file_path)

    return {
        "msg": "QR generated",
        "qr_url": f"/uploads/qr/book_{book_id}.png"
    }

@router.post("/add-book", status_code=201)
def add_book(
    data: BookCreate,
    lang: str = "en",
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("add_book"))
):

    try:
        book = db.query(Book).filter(
            Book.title == data.title.strip(),
            Book.author == data.author.strip()
        ).first()

        if book:
            book.quantity += data.quantity

            db.commit()
            db.refresh(book)

            return success_response(messages[lang]["book_restocked"],
                {
                    "book_id": book.id,
                    "quantity": book.quantity
                },
                200
            )
        
        new_book = Book(
            title=data.title.strip(),
            author=data.author.strip(),
            category=data.category.strip(),
            quantity=data.quantity,
            is_premium=data.is_premium
        )

        db.add(new_book)
        db.commit()
        db.refresh(new_book)

        return success_response(messages[lang]["book_added"],
            {"book_id": new_book.id},
            201
        )

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"Failed to add book: {str(e)}"
        )
    
@router.get("/pagination-sort")
def sort_books(

    skip: int = 0,
    limit: int = 10,
    sort_by: str = None,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_all_books"))):
    try:
        query = db.query(Book)

        if sort_by == "latest":
            query = query.order_by(Book.id.desc())

        elif sort_by == "oldest":
            query = query.order_by(Book.id.asc())

        elif sort_by == "title":
           query = query.order_by(func.lower(Book.title))
        else:
            query = query.order_by(Book.id.desc()) 

        if limit > 50:
            limit = 50

        total = query.count()
        books = query.offset(skip).limit(limit).all()

        return success_response(
            "Books fetched successfully",
            {
                "total": total,
                "skip": skip,
                "limit": limit,
                "books": books
            },
            200
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@router.get("/search-books")
def search_books(
    search: str = None,
    category: str = None,
    available: bool = None,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_books"))
):
    query = db.query(Book)

    if search:
        query = query.filter(Book.title.ilike(f"%{search}%"))

    if category:
        query = query.filter(Book.category.ilike(f"%{category}%"))

    if available is not None:
        if available:
            query = query.filter(Book.quantity > 0)   
        else:
            query = query.filter(Book.quantity == 0)

    return query.all()

@router.get("/all")
def get_all_books(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_all_books"))
):
    try:
        books = db.query(Book).all()

        return success_response(
            "Books fetched successfully",
            {"books": books}
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
    
@router.post("/upload-pdf/{book_id}")
async def upload_pdf(
    book_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("upload_pdf"))
):
   
    if not file.filename.endswith(".pdf"):
        return {"error": "Only PDF files allowed"}

    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())

    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        return {"error": "Book not found"}

    book.pdf_file = f"/uploads/{file.filename}"

    db.commit()

    return {
        "msg": "PDF uploaded successfully",
        "pdf_url": book.pdf_file
    }    

@router.get("/me")
def get_subscription(
    db: Session = Depends(get_db),
   current_user = Depends(check_permission("get_subscription"))
):
    user = db.query(User).filter(User.id == current_user.id).first()

    return {
        "username": user.username,
        "email": user.email,
        "subscription": user.subscription
    }

@router.get("/category-count")
def category_count(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_all_books"))
):
    return db.query(
        Book.category,
        func.count(Book.id)
    ).group_by(Book.category).all()

@router.get("/availability-status")
def availability_status(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_all_books"))
):
    available = db.query(Book).filter(Book.quantity > 0).count()
    out = db.query(Book).filter(Book.quantity == 0).count()

    return {
        "available": available,
        "out_of_stock": out
    }

@router.get("/recent")
def recent_books(db: Session = Depends(get_db),current_user = Depends(check_permission("view_books"))
):
    books = db.query(Book).order_by(Book.id.desc()).limit(5).all()

    return [
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "category": b.category
        }
        for b in books
    ]

@router.get("/available")
def available_books(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_books"))
):
    return db.query(Book).filter(Book.quantity > 0).all()

@router.get("/logs")
def get_logs(db: Session = Depends(get_db),current_user = Depends(check_permission("view_books"))
):
    logs = db.query(ActivityLog).all()
    return logs

@router.get("/book/{book_id}")
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    book = db.query(Book).filter(Book.id == book_id).first()

    if not book:
        raise HTTPException(404, "Book not found")

    track_behavior(db, current_user.id, book, "VIEW")

    return book
