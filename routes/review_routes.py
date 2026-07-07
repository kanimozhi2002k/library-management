from fastapi import APIRouter, Depends,HTTPException, status
from sqlalchemy.orm import Session
from database.db import get_db
from models.review_model import Review 
from models.user_model import User
from utils.response import success_response
from utils.permissions import check_permission

router = APIRouter(prefix="/reviews",tags=["Admin/Librarian"])
    
@router.get("/reviews/{book_id}")
def get_reviews(book_id: int, db: Session = Depends(get_db),current_user = Depends(check_permission("view_books"))):
    try:
        if book_id <= 0:
            raise HTTPException(
                status_code=400,
                detail="Invalid book_id"
            )

        reviews = db.query(Review).filter(
            Review.book_id == book_id
        ).all()

        if not reviews:
            raise HTTPException(
                status_code=404,
                detail="No reviews found for this book"
            )

        result = [
            {
                "user_id": r.user_id,
                "rating": r.rating,
                "comment": r.comment
            }
            for r in reviews
        ]

        return success_response(
            "Reviews fetched successfully",
            {
                "count": len(result),
                "reviews": result
            },
            200 
        )

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )

@router.get("/ratings", status_code=status.HTTP_200_OK) 
def get_all_ratings(db: Session = Depends(get_db), current_user = Depends(check_permission("view_all_reviews"))):
    try:
        reviews = db.query(Review).all()

        if not reviews:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No ratings found"
            )

        result = []

        for r in reviews:
            result.append({
                "book_id": r.book_id,
                "rating": r.rating
            })

        return {
            "status": status.HTTP_200_OK,
            "message": "Ratings fetched successfully",
            "data": result
        }

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )
    

@router.delete("/delete-email/{email}")
def delete_user_email(
    email: str,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("delete_user"))  
):
    try:
        user = db.query(User).filter(User.email == email).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        db.delete(user)
        db.commit()

        return {"msg": "User deleted successfully"}

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
        

@router.get("/admin/users")
def get_all_users(db: Session = Depends(get_db), current_user = Depends(check_permission("view_users"))):
    try:
        users = db.query(User).all()

        if not users:
            return success_response(
                "No users found",
                {"users": []}
            )

        result = []

        for user in users:
            result.append({
                "id": user.id,
                "name": user.username,
                "email": user.email
            })

        return success_response(
            "Users fetched successfully",
            {"users": result}
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
