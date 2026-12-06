"""FastAPI app: JSON API under /api plus one HTML page at /."""

import os
from datetime import date, datetime
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app import db

TEMPLATES = Jinja2Templates(directory=Path(__file__).parent / "templates")


class BookingIn(BaseModel):
    room_id: int
    title: str
    start: datetime
    end: datetime


def create_app(db_path: str | None = None) -> FastAPI:
    db_path = db_path or os.environ.get("ROOMS_DB", "rooms.db")
    db.init_db(db_path)

    app = FastAPI(title="Room Booking")

    @app.get("/", response_class=HTMLResponse)
    def index(request: Request):
        today = date.today().isoformat()
        return TEMPLATES.TemplateResponse(
            request,
            "index.html",
            {
                "rooms": db.list_rooms(db_path),
                "bookings": db.list_bookings(db_path, day=today),
                "today": today,
            },
        )

    @app.post("/book")
    def book_from_form(
        room_id: int = Form(...),
        title: str = Form(...),
        start: datetime = Form(...),
        end: datetime = Form(...),
    ):
        if db.get_room(db_path, room_id) is None:
            raise HTTPException(status_code=404, detail="Room not found")
        db.create_booking(
            db_path, room_id, title, start.isoformat(), end.isoformat()
        )
        return RedirectResponse(url="/", status_code=303)

    @app.get("/api/rooms")
    def api_rooms():
        return db.list_rooms(db_path)

    @app.get("/api/bookings")
    def api_bookings(day: str | None = None):
        return db.list_bookings(db_path, day=day)

    @app.post("/api/bookings", status_code=201)
    def api_create_booking(booking: BookingIn):
        if db.get_room(db_path, booking.room_id) is None:
            raise HTTPException(status_code=404, detail="Room not found")
        return db.create_booking(
            db_path,
            booking.room_id,
            booking.title,
            booking.start.isoformat(),
            booking.end.isoformat(),
        )

    return app


app = create_app()
