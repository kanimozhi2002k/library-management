from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.feedback_model import RecommendationFeedback
from utils.permissions import check_permission

router = APIRouter(prefix="/feedback",tags=["Feedback"])

@router.post("/")
def give_feedback(
    book_id: int,
    feedback: str,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("give_feedback"))
):

    data = RecommendationFeedback(
        user_id=current_user.id,
        book_id=book_id,
        feedback=feedback
    )

    db.add(data)
    db.commit()

    return {
        "msg": "Feedback stored"
    }