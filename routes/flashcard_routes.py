from fastapi import APIRouter
from schemas.flashcard_schema import FlashcardSchema
from services.flashcard_service import generate_flashcards

router = APIRouter(
    prefix="/flashcards",
    tags=["Flashcards"]
)

@router.post("/")
def create_flashcards(data: FlashcardSchema):

    result = generate_flashcards(data.text)

    return {
        "flashcards": result
    }