from sqlalchemy import Column, Integer, String
from database.db import Base

class BlacklistedToken(Base):
    __tablename__ = "blacklisted_tokens"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(300), unique=True, nullable=False)