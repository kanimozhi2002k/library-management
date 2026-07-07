from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_behavior_model import UserBehavior
from utils.permissions import check_permission

router = APIRouter(prefix="/activity",tags=["Activity"])


def get_time_slot(hour):
    if 0 <= hour < 6:
        return "night"
    elif 6 <= hour < 12:
        return "morning"
    elif 12 <= hour < 18:
        return "afternoon"
    else:
        return "evening"


@router.get("/pattern")
def user_activity_pattern(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_activity"))
):
    records = db.query(UserBehavior).filter(
        UserBehavior.user_id == current_user.id
    ).all()

    if not records:
        return {"msg": "No activity found"}

    time_count = {
        "morning": 0,
        "afternoon": 0,
        "evening": 0,
        "night": 0
    }

    for r in records:
        hour = r.timestamp.hour
        slot = get_time_slot(hour)
        time_count[slot] += 1

    most_active = max(time_count, key=time_count.get)

    return {
        "time_distribution": time_count,
        "most_active_time": most_active
    }