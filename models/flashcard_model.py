from sqlalchemy import Column, Integer, String
from database.db import Base

class Flashcard(Base):
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)

    question = Column(String(500))
    answer = Column(String(1000))

    book_id = Column(Integer)