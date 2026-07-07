from sqlalchemy import Column, Integer, String, ForeignKey
from database.db import Base

class LearningData(Base):
    __tablename__ = "learning_data"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"))

    topic = Column(String(100))

    score = Column(Integer)