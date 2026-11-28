from datetime import datetime
from uuid import UUID

from sqlalchemy import (Boolean, CheckConstraint, DateTime, ForeignKey, ForeignKeyConstraint,
                        Index, String, UniqueConstraint, text, true)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Department(Base):
    __tablename__ = "departments"
    __table_args__ = (
        ForeignKeyConstraint(
            ["head_employee_id", "id"], ["employees.id", "employees.department_id"],
            name="fk_departments_head_in_department", use_alter=True,
        ),
    )
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement="ignore_fk")
    name: Mapped[str] = mapped_column(String(160))
    head_employee_id: Mapped[int | None] = mapped_column(unique=True)
    acting_head_employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employees.id", name="fk_departments_acting_head", use_alter=True)
    )


class Position(Base):
    __tablename__ = "positions"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(160))


class Employee(Base):
    __tablename__ = "employees"
    __table_args__ = (
        UniqueConstraint("id", "department_id", name="uq_employees_id_department"),
        CheckConstraint("employment_status IN ('employed', 'dismissed')", name="ck_employment_status"),
        CheckConstraint("availability_status IN ('working', 'on_leave', 'sick_leave')",
                        name="ck_availability_status"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    department_id: Mapped[int] = mapped_column(ForeignKey("departments.id"))
    position_id: Mapped[int] = mapped_column(ForeignKey("positions.id"))
    full_name: Mapped[str] = mapped_column(String(200))
    employment_status: Mapped[str] = mapped_column(String(16), server_default="employed")
    availability_status: Mapped[str] = mapped_column(String(16), server_default="working")


class Account(Base):
    __tablename__ = "accounts"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employees.id"), unique=True)
    login: Mapped[str] = mapped_column(String(100), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, server_default=true())


class AuthSession(Base):
    __tablename__ = "auth_sessions"
    __table_args__ = (
        Index("uq_auth_sessions_active_account", "account_id", unique=True,
              postgresql_where=text("revoked_at IS NULL")),
    )
    id: Mapped[UUID] = mapped_column(primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id"))
    refresh_token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
