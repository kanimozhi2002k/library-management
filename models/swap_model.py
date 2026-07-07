from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from datetime import datetime
from database.db import Base

class BookSwap(Base):
    __tablename__ = "book_swaps"

    id = Column(Integer, primary_key=True, index=True)

    requester_id = Column(Integer, ForeignKey("users.id"))
    requester_book_id = Column(Integer, ForeignKey("books.id"))

    receiver_id = Column(Integer, ForeignKey("users.id"))
    receiver_book_id = Column(Integer, ForeignKey("books.id"))

    status = Column(String(20), default="pending")  # pending / approved / rejected

    created_at = Column(DateTime, default=datetime.utcnow)