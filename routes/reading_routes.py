from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.reading_progress_model import ReadingProgress
from utils.permissions import check_permission
from datetime import datetime

router = APIRouter(prefix="/reading",tags=["Reading Tracker"])

@router.post("/update")
def update_progress(
    book_id: int,
    current_page: int,
    total_pages: int,
    reading_time: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("read_book"))
):

    progress = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == current_user.id,
        ReadingProgress.book_id == book_id
    ).first()

    completion = int((current_page / total_pages) * 100)

    if progress:

        progress.current_page = current_page
        progress.total_pages = total_pages
        progress.reading_time += reading_time
        progress.completion_percentage = completion
        progress.last_opened = datetime.utcnow()

    else:

        progress = ReadingProgress(
            user_id=current_user.id,
            book_id=book_id,
            current_page=current_page,
            total_pages=total_pages,
            reading_time=reading_time,
            completion_percentage=completion
        )

        db.add(progress)

    db.commit()

    return {
        "msg": "Reading progress updated",
        "completion": f"{completion}%"
    }

@router.get("/my-progress")
def my_progress(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("read_book"))
):

    data = db.query(ReadingProgress).filter(
        ReadingProgress.user_id == current_user.id
    ).all()

    return data