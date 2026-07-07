from sqlalchemy import func
from models.user_behavior_model import UserBehavior

def get_preferred_category(db, user_id):
    result = db.query(
        UserBehavior.category,
        func.count(UserBehavior.category).label("count")
    ).filter(
        UserBehavior.user_id == user_id
    ).group_by(
        UserBehavior.category
    ).order_by(
        func.count(UserBehavior.category).desc()
    ).first()

    return result[0] if result else None