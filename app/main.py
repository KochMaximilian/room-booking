"""FastAPI app: JSON API under /api plus one HTML page at /."""

import csv
import io
import os
from datetime import date, datetime
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app import db

TEMPLATES = Jinja2Templates(directory=Path(__file__).parent / "templates")


def csv_safe_text(value: str) -> str:
    if value.lstrip(" ").startswith(("\t", "\r", "\n")) or value.lstrip().startswith(
        ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    ):
        return "'" + value
    return value


class BookingIn(BaseModel):
    room_id: int
    title: str
    start: datetime
    end: datetime


def create_app(db_path: str | None = None) -> FastAPI:
    db_path = db_path or os.environ.get("ROOMS_DB", "rooms.db")
    db.init_db(db_path)

    app = FastAPI(title="Room Booking")

    def render_index(request: Request, free_rooms=None, error=None, status_code=200):
        today = date.today().isoformat()
        return TEMPLATES.TemplateResponse(
            request,
            "index.html",
            {
                "rooms": db.list_rooms(db_path),
                "bookings": db.list_bookings(db_path, day=today),
                "today": today,
                "free_rooms": free_rooms,
                "error": error,
            },
            status_code=status_code,
        )

    @app.get("/", response_class=HTMLResponse)
    def index(
        request: Request, free_start: datetime | None = None, free_end: datetime | None = None
    ):
        if (free_start is None) != (free_end is None):
            raise HTTPException(status_code=422, detail="Provide both start and end times.")
        free_rooms = None
        if free_start is not None and free_end is not None:
            free_rooms = db.list_free_rooms(db_path, free_start.isoformat(), free_end.isoformat())
        return render_index(request, free_rooms=free_rooms)

    @app.post("/book")
    def book_from_form(
        request: Request,
        room_id: int = Form(...),
        title: str = Form(...),
        start: datetime = Form(...),
        end: datetime = Form(...),
    ):
        if db.get_room(db_path, room_id) is None:
            raise HTTPException(status_code=404, detail="Room not found")
        try:
            db.create_booking(db_path, room_id, title, start.isoformat(), end.isoformat())
        except db.BookingConflict as exc:
            return render_index(request, error=str(exc), status_code=409)
        return RedirectResponse(url="/", status_code=303)

    @app.get("/api/rooms")
    def api_rooms():
        return db.list_rooms(db_path)

    @app.get("/api/rooms/free")
    def api_free_rooms(start: datetime, end: datetime):
        return db.list_free_rooms(db_path, start.isoformat(), end.isoformat())

    @app.get("/api/bookings")
    def api_bookings(day: str | None = None):
        return db.list_bookings(db_path, day=day)

    @app.get("/api/bookings.csv")
    def api_bookings_csv():
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(["id", "room", "title", "start", "end"])
        for booking in db.list_bookings(db_path):
            writer.writerow(
                [
                    booking["id"],
                    csv_safe_text(booking["room_name"]),
                    csv_safe_text(booking["title"]),
                    booking["start"],
                    booking["end"],
                ]
            )
        return Response(
            content=output.getvalue(),
            media_type="text/csv",
            headers={"Content-Disposition": 'attachment; filename="bookings.csv"'},
        )

    @app.post("/api/bookings", status_code=201)
    def api_create_booking(booking: BookingIn):
        if db.get_room(db_path, booking.room_id) is None:
            raise HTTPException(status_code=404, detail="Room not found")
        try:
            return db.create_booking(
                db_path,
                booking.room_id,
                booking.title,
                booking.start.isoformat(),
                booking.end.isoformat(),
            )
        except db.BookingConflict as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc

    return app


app = create_app()
