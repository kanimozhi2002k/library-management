from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.book_model import Book
from utils.permissions import check_permission
from services.recommendation_service import get_preferred_category

router = APIRouter(prefix="/recommend", tags=["Recommendation"])

@router.get("/")
def recommend_books(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_recommendation"))
):
    category = get_preferred_category(db, current_user.id)

    if not category:
        return {"msg": "No behavior data yet"}

    books = db.query(Book).filter(
        Book.category == category
    ).limit(5).all()

    return {
        "preferred_category": category,
        "recommended_books": books
    }