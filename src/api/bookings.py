from fastapi import APIRouter

from src.exceptions import (
    AllRoomsAreBookedException,
    RoomNotFoundHTTPException,
    AllRoomsAreBookedHTTPException,
    RoomNotFoundException,
    BookingNotFoundException,
    BookingNotFoundHTTPException
)
from src.api.dependecies import DBDep, UserIdDep
from src.schemas.bookings import BookingRequest
from src.services.bookings import BookingService

router = APIRouter(prefix="/bookings", tags=["Бронирования"])


@router.get("", summary="Получение всех бронирований")
async def get_all_bookings(db: DBDep):
    return await BookingService(db).get_all_bookings()


@router.get("/me", summary="Получение только своих бронирований")
async def get_my_bookings(db: DBDep, user_id: UserIdDep):
    return await BookingService(db).get_my_bookings(user_id=user_id)


@router.post("", summary="Добавление бронирования")
async def add_booking(db: DBDep, booking_data: BookingRequest, user_id: UserIdDep):
    try:
        booking = await BookingService(db).add_booking(booking_data, user_id)
    except RoomNotFoundException:
        raise RoomNotFoundHTTPException
    except AllRoomsAreBookedException:
        raise AllRoomsAreBookedHTTPException

    return {"status": "OK", "data": booking}


@router.delete("/{booking_id}", summary="Удаление бронирования")
async def delete_booking(db: DBDep, booking_id: int) -> dict:
    try:
        await BookingService(db).delete_booking(booking_id)
    except BookingNotFoundException:
        raise BookingNotFoundHTTPException
    
    return {"status": "OK"}
