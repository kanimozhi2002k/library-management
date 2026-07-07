from fastapi import APIRouter, UploadFile, File
from services.audiobook_service import pdf_to_audio
import os

router = APIRouter(prefix="/audiobook", tags=["Audiobook"])

@router.post("/")
async def create_audiobook(file: UploadFile = File(...)):

    pdf_path = f"uploads/{file.filename}"

    with open(pdf_path, "wb") as f:
        f.write(await file.read())

    audio_path = f"audiobooks/{file.filename}.mp3"

    pdf_to_audio(pdf_path, audio_path)

    return {
        "message": "Audiobook generated",
        "audio_file": audio_path
    }