from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from models.swap_model import BookSwap
from models.issue_model import IssueBook
from utils.permissions import check_permission

router = APIRouter(prefix="/swaps",tags=["Swap"])

@router.post("/request")
def swap_request(
    requester_book_id: int,
    receiver_id: int,
    receiver_book_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("swap_request"))
):
    
    my_book = db.query(IssueBook).filter(
        IssueBook.user_id == current_user.id,
        IssueBook.book_id == requester_book_id,
        IssueBook.return_date == None
    ).first()

    if not my_book:
        raise HTTPException(400, "You don't have this book")

   
    receiver_book = db.query(IssueBook).filter(
        IssueBook.user_id == receiver_id,
        IssueBook.book_id == receiver_book_id,
        IssueBook.return_date == None
    ).first()

    if not receiver_book:
        raise HTTPException(400, "Receiver doesn't have that book")

    swap = BookSwap(
        requester_id=current_user.id,
        requester_book_id=requester_book_id,
        receiver_id=receiver_id,
        receiver_book_id=receiver_book_id
    )

    db.add(swap)
    db.commit()

    return {"msg": "Swap request sent"}

@router.put("/approve/{swap_id}")
def approve_swap(
    swap_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("swap_approve"))
):
    swap = db.query(BookSwap).filter(BookSwap.id == swap_id).first()

    if not swap:
        raise HTTPException(404, "Swap not found")

    if swap.receiver_id != current_user.id:
        raise HTTPException(403, "Not allowed")

    if swap.status != "pending":
        raise HTTPException(400, "Already processed")

  
    req_book = db.query(IssueBook).filter(
        IssueBook.user_id == swap.requester_id,
        IssueBook.book_id == swap.requester_book_id,
        IssueBook.return_date == None
    ).first()

    rec_book = db.query(IssueBook).filter(
        IssueBook.user_id == swap.receiver_id,
        IssueBook.book_id == swap.receiver_book_id,
        IssueBook.return_date == None
    ).first()

    if not req_book or not rec_book:
        raise HTTPException(400, "Books not valid")

   
    req_book.user_id = swap.receiver_id
    rec_book.user_id = swap.requester_id

    swap.status = "approved"

    db.commit()

    return {"msg": "Swap successful"}

@router.put("/reject/{swap_id}")
def reject_swap(
    swap_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("swap_reject"))
):
    swap = db.query(BookSwap).filter(BookSwap.id == swap_id).first()

    if not swap or swap.receiver_id != current_user.id:
        raise HTTPException(403, "Not allowed")

    swap.status = "rejected"
    db.commit()

    return {"msg": "Swap rejected"}