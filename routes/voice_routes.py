from fastapi import APIRouter, UploadFile, File, Depends
from sqlalchemy.orm import Session
import speech_recognition as sr
import os
from database.db import get_db
from models.book_model import Book
from utils.permissions import check_permission

router = APIRouter(prefix="/voice", tags=["Voice Search"])

@router.post("/search")
async def voice_search(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: dict = Depends(check_permission("voice_search"))
):
    recognizer = sr.Recognizer()

    temp_file = f"temp_{file.filename}"

    with open(temp_file, "wb") as f:
        f.write(await file.read())

    with sr.AudioFile(temp_file) as source:
        audio = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio)
    except sr.UnknownValueError:
        return {"msg": "Could not understand audio"}
    except sr.RequestError:
        return {"msg": "Speech service error"}

    books = db.query(Book).filter(
        Book.title.ilike(f"%{text}%")
    ).all()

    os.remove(temp_file)

    return {
        "recognized_text": text,
        "results": [
            {"id": b.id, "title": b.title, "author": b.author}
              for b in books]
}