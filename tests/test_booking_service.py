import pytest

from booking_service import BookingError, BookingService


def test_service_can_work_without_server():
    service = BookingService({"A", "B"})
    assert service.get_active_ids() == []
    result = service.create_booking("b1", "A", 10, 12)
    assert result == "b1"
    assert service.get_active_ids() == ["b1"]
    service.cancel_booking("b1")
    assert service.get_active_ids() == []
    assert service.is_id_used("b1")


def test_service_rejects_unknown_room():
    service = BookingService({"A", "B"})
    with pytest.raises(BookingError) as error:
        service.create_booking("b1", "C", 10, 12)

    assert error.value.status_code == 404
    assert error.value.code == "unknown_room"
    assert service.get_active_ids() == []
    assert not service.is_id_used("b1")


def test_service_rejects_invalid_interval():
    service = BookingService({"A", "B"})
    with pytest.raises(BookingError) as error:
        service.create_booking("b1", "A", 12, 10)

    assert error.value.status_code == 422
    assert error.value.code == "invalid_interval"
    assert service.get_active_ids() == []


def test_service_rejects_overlap():
    service = BookingService({"A", "B"})
    service.create_booking("b1", "A", 10, 12)
    with pytest.raises(BookingError) as error:
        service.create_booking("b2", "A", 11, 13)

    assert error.value.status_code == 409
    assert error.value.code == "overlap"
    assert service.get_active_ids() == ["b1"]
    assert not service.is_id_used("b2")


def test_duplicate_id_has_priority():
    service = BookingService({"A", "B"})
    service.create_booking("b1", "A", 10, 12)
    with pytest.raises(BookingError) as error:
        service.create_booking("b1", "C", 15, 10)

    assert error.value.status_code == 409
    assert error.value.code == "duplicate_id"


def test_cancel_nonexistent_booking():
    service = BookingService({"A", "B"})
    with pytest.raises(BookingError) as error:
        service.cancel_booking("missing")

    assert error.value.status_code == 404
    assert error.value.code == "not_active"


def test_successful_id_remains_reserved():
    service = BookingService({"A", "B"})
    service.create_booking("b1", "A", 10, 12)
    service.cancel_booking("b1")
    with pytest.raises(BookingError) as error:
        service.create_booking("b1", "A", 14, 15)

    assert error.value.code == "duplicate_id"
    assert service.get_active_ids() == []


def test_rejected_id_can_be_used_later():
    service = BookingService({"A", "B"})
    with pytest.raises(BookingError):
        service.create_booking("b1", "A", 12, 12)

    service.create_booking("b1", "A", 10, 12)
    assert service.get_active_ids() == ["b1"]


def test_adjacent_intervals_are_allowed():
    service = BookingService({"A", "B"})
    service.create_booking("b1", "A", 10, 12)
    service.create_booking("b2", "A", 12, 13)
    assert service.get_active_ids() == ["b1", "b2"]


def test_different_rooms_can_be_booked_simultaneously():
    service = BookingService({"A", "B"})
    service.create_booking("b1", "A", 10, 12)
    service.create_booking("b2", "B", 10, 12)
    assert service.get_active_ids() == ["b1", "b2"]


def test_ci_failure_example():
    assert 1 == 2
