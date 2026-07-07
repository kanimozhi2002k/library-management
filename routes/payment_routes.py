from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.db import get_db
from models.issue_model import IssueBook
import razorpay
from utils.permissions import check_permission

router = APIRouter(prefix="/payments",tags=["Payment"])

client = razorpay.Client(auth=("YOUR_KEY", "YOUR_SECRET"))

@router.post("/pay-fine/{issue_id}")
def pay_fine(issue_id: int, db: Session = Depends(get_db),current_user = Depends(check_permission("pay_fine"))):

    issue = db.query(IssueBook).filter(IssueBook.id == issue_id).first()

    if not issue:
        return {"msg": "Issue not found"}

    if issue.fine_amount <= 0:
        return {"msg": "No fine to pay"}

    order = client.order.create({
        "amount": issue.fine_amount * 100,
        "currency": "INR"
    })

    return {
        "order_id": order["id"],
        "amount": issue.fine_amount
    }

@router.post("/verify-fine-payment")
def verify_fine_payment(issue_id: int, db: Session = Depends(get_db),current_user = Depends(check_permission("verify_payment"))):

    issue = db.query(IssueBook).filter(IssueBook.id == issue_id).first()

    if not issue:
        return {"msg": "Issue not found"}

    issue.fine_paid = True
    db.commit()

    return {"msg": "Fine payment successful"}