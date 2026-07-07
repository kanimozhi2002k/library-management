from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database.db import engine, Base
from routes import (
    book_routes,
    review_routes,
    user_routes,
    issue_routes,
    report_routes
)
from routes import swap_routes
from routes import favorite_routes
from routes import recommend_routes
from routes import voice_routes
from routes import payment_routes
from routes import activity_routes
from routes import feedback_routes
from routes import reading_routes
from routes import graph_routes
from routes import mentor_routes
from routes import message_routes
from routes.websocket_routes import router as websocket_router
from routes import announcement_routes
from routes.ocr_routes import router as ocr_router
from routes.audiobook_routes import router as audiobook_router
from routes.flashcard_routes import router as flashcard_router

"""
from dotenv import load_dotenv
from apscheduler.schedulers.background import BackgroundScheduler
from services.reminder_service import send_due_reminders
load_dotenv()
"""
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Library Management API", version="1.0.0")

"""
scheduler = BackgroundScheduler()
scheduler.add_job(send_due_reminders, "interval", minutes=1)
scheduler.start()
"""

app.include_router(user_routes.router)
app.include_router(issue_routes.router)
app.include_router(book_routes.router)
app.include_router(review_routes.router)
app.include_router(report_routes.router)
app.include_router(swap_routes.router)
app.include_router(favorite_routes.router)
app.include_router(recommend_routes.router)
app.include_router(voice_routes.router)
app.include_router(payment_routes.router)
app.include_router(activity_routes.router)
app.include_router(feedback_routes.router)
app.include_router(reading_routes.router)
app.include_router(graph_routes.router)
app.include_router(mentor_routes.router)
app.include_router(message_routes.router)
app.include_router(websocket_router)
app.include_router(announcement_routes.router)
app.include_router(ocr_router)
app.include_router(audiobook_router)
app.include_router(flashcard_router)

app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads") 