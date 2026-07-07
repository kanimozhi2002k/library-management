from fastapi import Depends, HTTPException
from utils.deps import get_current_user

def require_role(allowed_roles: list):
    def role_checker(current_user = Depends(get_current_user)):
        print("CURRENT USER:", current_user)   
        print("ROLE:", current_user.get("role"))

        if current_user.get("role") not in allowed_roles:
            raise HTTPException(status_code=403, detail="Access denied")

        return current_user
    return role_checker