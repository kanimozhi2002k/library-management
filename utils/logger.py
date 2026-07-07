from models.log_model import ActivityLog

def create_log(db, user_id, action, description):
    print("LOG FUNCTION CALLED")
    log = ActivityLog(
        user_id=user_id,
        action=action,
        description=description
    )
    db.add(log)
    db.commit()