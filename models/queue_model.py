from sqlalchemy import Column, Integer, DateTime
from datetime import datetime
from database.db import Base

class BookQueue(Base):
    __tablename__ = "book_queue"

    id = Column(Integer, primary_key=True, index=True)
    book_id = Column(Integer)
    user_id = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)