from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.learning_model import LearningData
from models.book_model import Book
from utils.permissions import check_permission

router = APIRouter(prefix="/mentor",tags=["AI Mentor"]
                   )
@router.get("/advice")
def mentor_advice(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_mentor"))
):

    weak_topics = db.query(LearningData).filter(
        LearningData.user_id == current_user.id,
        LearningData.score < 50
    ).all()

    if not weak_topics:
        return {
            "msg": "You are doing well"
        }

    result = []

    for item in weak_topics:

        books = db.query(Book).filter(
            Book.category.ilike(f"%{item.topic}%")
        ).all()

        result.append({
            "weak_topic": item.topic,
            "score": item.score,
            "recommended_books": books
        })

    return result