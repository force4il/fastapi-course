from src.schemas.facilities import FacilityAdd, Facility
from src.services.base import BaseService
from src.tasks.tasks import test_task
from src.exceptions import ObjectNotFoundException, FacilityNotFoundException


class FacilityService(BaseService):
    async def create_facility(self, facility_data: FacilityAdd) -> Facility:
        facility = await self.db.facilities.add(facility_data)
        await self.db.commit()

        test_task.delay()

        return facility

    async def get_facilities(self):
        return await self.db.facilities.get_all()

    async def delete_facility(self, facility_id: int) -> None:
        try:
            await self.db.facilities.delete(id=facility_id)
            await self.db.commit()
        except ObjectNotFoundException:
            raise FacilityNotFoundException
