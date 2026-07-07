from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship
from database.db import Base

class Book(Base):
    __tablename__ = "books"

    id = Column(Integer, primary_key=True)
    title = Column(String(100))
    author = Column(String(100))
    category = Column(String(50))
    
    quantity = Column(Integer, default=1)  

    cover_image = Column(String(255), nullable=True)
    pdf_file = Column(String, nullable=True)
    is_premium = Column(Boolean, default=False)

    issued_books = relationship("IssueBook", back_populates="book")