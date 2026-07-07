from pydantic import BaseModel, EmailStr

class RegisterSchema(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str

class LoginSchema(BaseModel):
    username: str
    password: str
