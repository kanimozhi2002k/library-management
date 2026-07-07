from sqlalchemy import Column, Integer, ForeignKey, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from database.db import Base

class IssueBook(Base):
    __tablename__ = "issue_books"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    book_id = Column(Integer, ForeignKey("books.id"))
    
    issue_date = Column(DateTime, default=datetime.utcnow)
    due_date = Column(DateTime)
    return_date = Column(DateTime, nullable=True)

    fine_amount = Column(Integer, default=0)
    fine_paid = Column(Boolean, default=False)

    user = relationship("User", back_populates="issued_books")
    book = relationship("Book", back_populates="issued_books")