import os
import turtle
from pathlib import Path

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, ConfigDict, Field

from booking_service import (
    BookingError,
    BookingService,
    load_rooms,
)


class BookingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(strict=True, min_length=1, pattern=r"^[A-Za-z0-9_-]+$",)
    room: str = Field(strict=True, min_length=1)
    start: int = Field(strict=True)
    end: int = Field(strict=True)


def create_app(config_path: str | Path | None = None,) -> FastAPI:
    if config_path is not None:
        selected_path = Path(config_path)

    elif os.getenv("APP_CONFIG"):
        selected_path = Path(os.environ["APP_CONFIG"])

    else:
        selected_path = (Path(__file__).parent / "examples" / "config.json")

    rooms = load_rooms(selected_path)
    service = BookingService(rooms)
    app = FastAPI(title="Meeting Rooms Booking Service",
                  description="Variant 2: Meeting room for two.",
                  version="1.0.0")
    app.state.booking_service = service

    @app.post("/bookings", status_code=201)
    def create_booking(request: BookingRequest,) -> dict[str, str]:
        try:
            booking_id = service.create_booking(booking_id=request.id,
                                                room=request.room,
                                                start=request.start,
                                                end=request.end)
        except BookingError as error:
            raise HTTPException(status_code=error.status_code,
                                detail=error.code) from error

        return {"id": booking_id}

    @app.delete("/bookings/{booking_id}", status_code=204)
    def cancel_booking(booking_id: str) -> Response:
        try:
            service.cancel_booking(booking_id)
        except BookingError as error:
            raise HTTPException(status_code=error.status_code,
                                detail=error.code) from error

        return Response(status_code=204)

    @app.get("/state")
    def get_state() -> dict[str, list[str]]:
        return {"active_ids": service.get_active_ids()}

    return app


app = create_app()
