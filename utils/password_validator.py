import re
from fastapi import HTTPException

def validate_password(password: str):
    pattern = r"^(?=.*[A-Z])(?=.*[a-z])(?=.*[0-9])(?=.*[@$!%*?&]).{8,}$"

    if not re.match(pattern, password):
        raise HTTPException(
            status_code=400,
            detail="Password must be 8+ chars, include uppercase, lowercase, number, special char"
        )