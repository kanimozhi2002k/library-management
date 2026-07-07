from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database.db import get_db
from models.announcement_model import Announcement
from schemas.announcement_schema import AnnouncementCreate

router = APIRouter(prefix="/announcements", tags=["Announcements"])


@router.post("/create")
def create_announcement(
    data: AnnouncementCreate,
    db: Session = Depends(get_db)
):

    new_announcement = Announcement(
        title=data.title,
        message=data.message
    )

    db.add(new_announcement)
    db.commit()
    db.refresh(new_announcement)

    return {
        "message": "Announcement created",
        "data": new_announcement
    }

@router.get("/")
def get_announcements(db: Session = Depends(get_db)):

    announcements = db.query(Announcement).all()

    return announcements