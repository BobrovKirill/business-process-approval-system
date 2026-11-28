from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.dependencies import Config, DB, trusted_service
from app.schemas.personnel import EmployeeProfile, EmployeeSelection, IntrospectRequest, Introspection
from app.services.auth import identify


router = APIRouter(prefix="/internal", tags=["Интеграция"], dependencies=[Depends(trusted_service)])


@router.post("/auth/introspect", response_model_exclude_none=True)
async def introspect(data: IntrospectRequest, db: DB, config: Config) -> Introspection:
    employee_id = await identify(db, config, data.token)
    return Introspection(active=employee_id is not None, employee_id=employee_id)


@router.get("/employees")
async def employees(request: Request, db: DB) -> list[EmployeeProfile]:
    directory = await request.app.state.directory.profiles(db)
    return list(directory.values())


@router.post("/employees/batch")
async def employee_batch(data: EmployeeSelection, request: Request, db: DB) -> list[EmployeeProfile]:
    directory = await request.app.state.directory.profiles(db)
    return [directory[i] for i in dict.fromkeys(data.employee_ids) if i in directory]


@router.get("/employees/{employee_id}")
async def employee(employee_id: int, request: Request, db: DB) -> EmployeeProfile:
    directory = await request.app.state.directory.profiles(db)
    if employee_id not in directory:
        raise HTTPException(404, "Сотрудник не найден")
    return directory[employee_id]
