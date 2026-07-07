from models.user_behavior_model import UserBehavior

def track_behavior(db, user_id, book, action):
    try:
        data = UserBehavior(
            user_id=user_id,
            book_id=book.id,
            category=book.category,
            action=action
        )
        db.add(data)
        db.commit()
    except Exception:
        db.rollback()