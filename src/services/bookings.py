from src.services.base import BaseService
from src.api.dependecies import UserIdDep
from src.schemas.bookings import BookingRequest, BookingAdd, Booking
from src.schemas.rooms import Room
from src.exceptions import ObjectNotFoundException, RoomNotFoundException, BookingNotFoundException


class BookingService(BaseService):
    async def get_all_bookings(self):
        return await self.db.bookings.get_all()

    async def get_my_bookings(self, user_id: UserIdDep):
        return await self.db.bookings.get_filtered(user_id=user_id)

    async def add_booking(self, booking_data: BookingRequest, user_id: UserIdDep) -> Booking:
        try:
            room: Room = await self.db.rooms.get_one(id=booking_data.room_id)
        except ObjectNotFoundException:
            raise RoomNotFoundException

        booking_add_data = BookingAdd(
            **booking_data.model_dump(), user_id=user_id, price=room.price
        )
        booking = await self.db.bookings.add_booking(booking_add_data, hotel_id=room.hotel_id)

        await self.db.commit()

        return booking

    async def delete_booking(self, booking_id: int) -> None:
        try:
            await self.db.bookings.delete(id=booking_id)
            await self.db.commit()
        except ObjectNotFoundException:
            raise BookingNotFoundException
