from sqlalchemy import Column, Integer, ForeignKey, DateTime
from database.db import Base
from datetime import datetime

class ReadingProgress(Base):

    __tablename__ = "reading_progress"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    book_id = Column(Integer, ForeignKey("books.id"))

    current_page = Column(Integer, default=0)

    total_pages = Column(Integer)

    reading_time = Column(Integer, default=0)

    completion_percentage = Column(Integer, default=0)

    last_opened = Column(DateTime, default=datetime.utcnow)