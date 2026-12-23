import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class Booking:
    id: str
    room: str
    start: int
    end: int


class BookingError(Exception):
    def __init__(self, status_code: int, code: str) -> None:
        self.status_code = status_code
        self.code = code
        super().__init__(code)


def load_rooms(config_path: str | Path) -> set[str]:
    path = Path(config_path)
    try:
        with path.open("r", encoding="utf-8") as file:
            data: Any = json.load(file)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Configuration file not found: {path}") from exc

    except json.JSONDecodeError as exc:
        raise RuntimeError(f"Invalid JSON configuration: {path}") from exc

    if not isinstance(data, dict):
        raise RuntimeError("Configuration must be a JSON object.")

    rooms = data.get("rooms")

    if (not isinstance(rooms, list)
            or not rooms
            or any(not isinstance(room, str)
            or not room for room in rooms)
            or len(rooms) != len(set(rooms))):
        raise RuntimeError('"rooms" must be a non-empty list of unique strings.')

    return set(rooms)


class BookingService:
    def __init__(self, rooms: set[str]) -> None:
        if (not rooms or any(not isinstance(room, str) or not room for room in rooms)):
            raise ValueError("rooms must be a non-empty set.")

        self._rooms = frozenset(rooms)
        self._active_bookings: dict[str, Booking] = {}
        self._used_ids: set[str] = set()

    def create_booking(self, booking_id: str, room: str, start: int, end: int) -> str:
        if booking_id in self._used_ids:
            raise BookingError(409, "duplicate_id")

        if room not in self._rooms:
            raise BookingError(404, "unknown_room")

        if not (0 <= start < end <= 24):
            raise BookingError(422, "invalid_interval")

        for booking in self._active_bookings.values():
            if booking.room != room:
                continue

            overlaps = (start < booking.end and booking.start < end)

            if overlaps:
                raise BookingError(409, "overlap")

        booking = Booking(id=booking_id, room=room, start=start, end=end)
        self._active_bookings[booking_id] = booking
        self._used_ids.add(booking_id)
        return booking_id

    def cancel_booking(self, booking_id: str) -> None:
        if booking_id not in self._active_bookings:
            raise BookingError(404, "not_active")

        del self._active_bookings[booking_id]

    def get_active_ids(self) -> list[str]:
        return sorted(self._active_bookings.keys())

    def get_active_bookings(self) -> tuple[Booking, ...]:
        return tuple(self._active_bookings[key]
                     for key in sorted(self._active_bookings))

    def is_id_used(self, booking_id: str) -> bool:
        return booking_id in self._used_ids