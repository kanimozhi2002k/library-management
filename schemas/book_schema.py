from pydantic import BaseModel

class BookCreate(BaseModel):
    title: str
    author: str
    category: str
    quantity: int
    is_premium: bool = False