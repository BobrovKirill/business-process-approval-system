import asyncio
from getpass import getpass
import sys

from sqlalchemy import select

from app.core.config import database_url
from app.core.database import connect
from app.core.security import passwords
from app.models.personnel import Account, Department, Employee, Position


DEMO = (
    ("user", "Петрова Анна Сергеевна", "Снабжение", "Начальник отдела снабжения"),
    ("ivanov", "Иванов Илья Олегович", "Строительство", "Руководитель строительства"),
)


async def main():
    engine, sessions = connect(database_url())
    try:
        async with sessions.begin() as db:
            for login, name, department_name, position_name in DEMO:
                if await db.scalar(select(Account.id).where(Account.login == login)) is not None:
                    print(f"{login} уже существует")
                    continue
                if sys.stdin.isatty():
                    password = getpass(f"Пароль для {login}: ")
                else:
                    password = sys.stdin.readline().rstrip("\r\n")
                if not 1 <= len(password) <= 512:
                    raise SystemExit(f"Для {login} требуется пароль от 1 до 512 символов")
                department = Department(name=department_name)
                position = Position(name=position_name)
                db.add_all([department, position])
                await db.flush()
                employee = Employee(full_name=name, department_id=department.id, position_id=position.id)
                db.add(employee)
                await db.flush()
                department.head_employee_id = employee.id
                db.add(Account(employee_id=employee.id, login=login, password_hash=passwords.hash(password)))
        print("Демоучётки готовы: user, ivanov")
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
