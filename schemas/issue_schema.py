from pydantic import BaseModel

class IssueSchema(BaseModel):
    user_id: int
    book_id: int

class ReturnSchema(BaseModel):
    issue_id: int