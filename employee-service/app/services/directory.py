from asyncio import Lock

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.employees import list_profiles
from app.schemas.personnel import EmployeeProfile


class EmployeeDirectory:
    def __init__(self):
        self._profiles: dict[int, EmployeeProfile] | None = None
        self._lock = Lock()

    async def profiles(self, db: AsyncSession) -> dict[int, EmployeeProfile]:
        async with self._lock:
            if self._profiles is None:
                rows = await list_profiles(db)
                self._profiles = {row.id: row for row in rows}
            return self._profiles
