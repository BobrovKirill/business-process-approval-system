from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.personnel import Department, Employee, Position
from app.schemas.personnel import EmployeeProfile


def profiles():
    return (select(Employee.id, Employee.full_name, Employee.department_id,
                   Department.name.label("department_name"), Position.name.label("position_name"))
            .join(Department, Employee.department_id == Department.id)
            .join(Position, Employee.position_id == Position.id))


async def get_profile(db: AsyncSession, employee_id: int) -> EmployeeProfile | None:
    row = (await db.execute(profiles().where(Employee.id == employee_id))).mappings().one_or_none()
    return EmployeeProfile.model_validate(row) if row else None


async def list_profiles(db: AsyncSession) -> list[EmployeeProfile]:
    rows = (await db.execute(profiles().order_by(Employee.full_name, Employee.id))).mappings()
    return [EmployeeProfile.model_validate(row) for row in rows]
