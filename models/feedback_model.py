from sqlalchemy import Column, Integer, String, ForeignKey
from database.db import Base

class RecommendationFeedback(Base):

    __tablename__ = "recommendation_feedback"

    id = Column(Integer, primary_key=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    book_id = Column(Integer, ForeignKey("books.id"))

    feedback = Column(String(20))