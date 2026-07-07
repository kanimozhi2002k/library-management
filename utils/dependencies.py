from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User

def admin_only(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admins only")

    return user