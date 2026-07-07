from fastapi import APIRouter, HTTPException,Depends,BackgroundTasks
from database.db import SessionLocal
from datetime import datetime, timedelta
from database.db import get_db 
from models.user_model import User
from schemas.user_schema import RegisterSchema, LoginSchema
from utils.hash import hash_password, verify_password
from utils.response import success_response
from models.book_model import Book
from sqlalchemy.orm import Session
from fastapi import Form, File, UploadFile
from models.review_model import Review
from models.token_model import BlacklistedToken
import os, uuid
from jose import jwt, JWTError
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from utils.jwt import create_access_token, create_refresh_token
from utils.jwt import SECRET_KEY,ALGORITHM
from utils.email import send_email
from utils.permissions import check_permission
from utils.auth import get_current_user

router = APIRouter(prefix="/users",tags=["Students"])

security = HTTPBearer()

@router.post("/register")
def register(
    data: RegisterSchema,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        
        existing_user = db.query(User).filter(User.email == data.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="User already exists")

    
        hashed_password = hash_password(data.password)

        
        new_user = User(
            username=data.username,
            email=data.email,
            password=hashed_password,
            role=data.role,
            subscription="free"
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        background_tasks.add_task(
            send_email,
            new_user.email,
            "Welcome to Library Management System",
            f"Hi {new_user.username}, your account created successfully!"
        )

        return {
            "message": "User created successfully",
            "user": {
                "id": new_user.id,
                "email": new_user.email
            }
        }

    except HTTPException as e:
        raise e

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/login")
def login(data: LoginSchema):
    db = SessionLocal()

    try:
        user = db.query(User).filter(
            User.username == data.username
        ).first()

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        if user.failed_attempts >= 5:
            raise HTTPException(
                status_code=403,
                detail="Account locked. Try later."
            )

        if not verify_password(data.password, user.password):

            user.failed_attempts += 1
            db.commit()

            remaining = 5 - user.failed_attempts

            raise HTTPException(
                status_code=401,
                detail=f"Wrong password. {remaining} attempts left"
            )

        user.failed_attempts = 0
        db.commit()

        payload = {
            "user_id": user.id,
            "role": user.role
        }

        access_token = create_access_token(payload)
        refresh_token = create_refresh_token(payload)

        return {
            "message": "Login successful",
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }

    finally:
        db.close()

@router.post("/logout")
def logout(
    current_user = Depends(get_current_user),   
    token: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    blacklisted = BlacklistedToken(token=token.credentials)

    db.add(blacklisted)
    db.commit()

    return {"msg": "Logged out successfully"}

@router.get("/profile")
def profile(current_user = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "name": current_user.username,
        "email": current_user.email,
        "role": current_user.role
    }

@router.get("/welcome")
def welcome(current_user = Depends(get_current_user)):
    return {"msg": f"Welcome {current_user.username}"}

@router.post("/refresh")
def refresh_token(token: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])

        if payload.get("type") != "refresh":
            raise HTTPException(status_code=403, detail="Invalid token type")

        new_access_token = create_access_token({
            "user_id": payload["user_id"],
            "role": payload["role"]
        })

        return {
            "access_token": new_access_token
        }

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")

@router.put("/forgot-password")
def forgot_password(email: str, new_password: str, db: Session = Depends(get_db)):
    try:
        user = db.query(User).filter(User.email == email).first()

        if not user:
            raise HTTPException(status_code=404, detail="Email not found")

        user.password = hash_password(new_password)
        db.commit()

        return success_response(
            "Password reset successful",
            {
                "email": user.email
            }
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/add-review")
async def add_review(
    book_id: int = Form(...),
    rating: int = Form(...),
    comment: str = Form(...),
    file: UploadFile = File(None),
    current_user = Depends(check_permission("add_review")),
    db: Session = Depends(get_db)
):
    try:
        user_id = current_user.id
        
        book = db.query(Book).filter(Book.id == book_id).first()
        if not book:
            raise HTTPException(status_code=404, detail="Book not found")

        existing = db.query(Review).filter(
            Review.book_id == book_id,
            Review.user_id == user_id
        ).first()

        if existing:
            raise HTTPException(status_code=400, detail="Already reviewed")

        image_url = None
        if file:
            os.makedirs("uploads", exist_ok=True)

            filename = f"{uuid.uuid4()}_{file.filename}"
            file_path = f"uploads/{filename}"

            with open(file_path, "wb") as buffer:
                buffer.write(await file.read())

            image_url = f"/uploads/{filename}"

        review = Review(
            rating=rating,
            comment=comment,
            book_id=book_id,
            user_id=user_id,
            image_url=image_url
        )

        db.add(review)
        db.commit()
        db.refresh(review)

        return success_response(
            "Review added successfully",
            {"review_id": review.id}
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    
@router.post("/upgrade")
def upgrade_subscription(
    db: Session = Depends(get_db),
   current_user = Depends(check_permission("get_subscription"))
):
    user = db.query(User).filter(User.id == current_user.id).first()

    user.subscription = "premium"
    db.commit()

    return {"msg": "Upgraded to premium"}

@router.get("/my")
def my_queue(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return db.query(BookQueue).filter(
        BookQueue.user_id == current_user.id
    ).all()