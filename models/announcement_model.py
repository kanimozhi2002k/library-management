from sqlalchemy import Column, Integer, String, DateTime
from database.db import Base
from datetime import datetime

class Announcement(Base):
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255))
    message = Column(String(1000))
    created_at = Column(DateTime, default=datetime.utcnow)