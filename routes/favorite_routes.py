from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from utils.permissions import check_permission
from database.db import get_db
from models.favorite_model import Favorite
from models.book_model import Book

router = APIRouter(prefix="/favorites", tags=["Favorites"])

@router.post("/")
def add_favorite(
    book_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("add_favorite"))
):    
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(404, "Book not found")

    existing = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.book_id == book_id
    ).first()

    if existing:
        raise HTTPException(400, "Already in favorites")

    fav = Favorite(
        user_id=current_user.id,
        book_id=book_id
    )

    db.add(fav)
    db.commit()

    return {"msg": "Added to favorites"}

@router.get("/")
def get_favorites(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_favorite"))
):
    return db.query(Favorite).filter(
        Favorite.user_id == current_user.id
    ).all()

@router.delete("/{book_id}")
def remove_favorite(
    book_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("remove_favorite"))
):
    fav = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.book_id == book_id
    ).first()

    if not fav:
        raise HTTPException(404, "Not in favorites")

    db.delete(fav)
    db.commit()

    return {"msg": "Removed from favorites"}