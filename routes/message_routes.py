from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.db import get_db
from models.message_model import Message
from models.user_model import User
from utils.permissions import check_permission

router = APIRouter(prefix="/messages",tags=["Messages"]
)

@router.post("/send")
def send_message(
    receiver_id: int,
    message: str,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("send_message"))
):

    receiver = db.query(User).filter(
        User.id == receiver_id
    ).first()

    if not receiver:
        raise HTTPException(
            status_code=404,
            detail="Receiver not found"
        )

    new_message = Message(
        sender_id=current_user.id,
        receiver_id=receiver_id,
        message=message
    )

    db.add(new_message)

    db.commit()

    return {
        "msg": "Message sent successfully"
    }

@router.get("/inbox")
def inbox(
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_messages"))
):

    messages = db.query(Message).filter(
        Message.receiver_id == current_user.id
    ).all()

    return messages

@router.put("/read/{message_id}")
def mark_as_read(
    message_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(check_permission("view_messages"))
):

    message = db.query(Message).filter(
        Message.id == message_id,
        Message.receiver_id == current_user.id
    ).first()

    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    message.is_read = True

    db.commit()
    db.refresh(message)

    return {
        "msg": "Message marked as read",
        "message": message
    }