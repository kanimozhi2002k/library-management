from pydantic import BaseModel

class FlashcardSchema(BaseModel):
    text: str