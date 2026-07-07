from pydantic import BaseModel

class AnnouncementCreate(BaseModel):
    title: str
    message: str