from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime
from database.db import Base

class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    action = Column(String(100))   
    description = Column(String(255))
    timestamp = Column(DateTime, default=datetime.utcnow)