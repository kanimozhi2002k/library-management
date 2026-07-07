from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import relationship
from database.db import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String(50), nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)

    password = Column(String(255), nullable=False)

    failed_attempts = Column(Integer, default=0)
    
    is_locked = Column(Boolean, default=False)
    
    lock_until = Column(DateTime, nullable=True)

    role = Column(String(20))
    subscription = Column(String(20), default="free")

    issued_books = relationship("IssueBook", back_populates="user")

    is_premium = Column(Boolean, default=False)
    