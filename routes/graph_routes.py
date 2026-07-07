from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.book_model import Book
from models.favorite_model import Favorite
from utils.permissions import check_permission
router = APIRouter(prefix="/graph",tags=["Knowledge Graph"])

@router.get("/recommend")
def graph_recommendation(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_books"))
):

    favorites = db.query(Favorite).filter(
        Favorite.user_id == current_user.id
    ).all()

    if not favorites:
        return {
            "msg": "No favorite books found"
        }

    categories = []

    for fav in favorites:

        book = db.query(Book).filter(
            Book.id == fav.book_id
        ).first()

        if book:
            categories.append(book.category)

    recommended_books = db.query(Book).filter(
        Book.category.in_(categories)
    ).all()

    return {
        "favorite_categories": categories,
        "recommendations": recommended_books
    }