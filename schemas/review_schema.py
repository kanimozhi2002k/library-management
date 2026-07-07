from pydantic import BaseModel, Field
from typing import Optional

class ReviewCreate(BaseModel):
    book_id: int
    rating: int = Field(..., ge=1, le=5)
    comment: str
    image_url:Optional[str]=None