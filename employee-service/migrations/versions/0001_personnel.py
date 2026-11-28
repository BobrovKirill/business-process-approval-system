"""Кадровый справочник и сессии сотрудников."""

from alembic import op
import sqlalchemy as sa


revision = "0001_personnel"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table("positions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
    )
    op.create_table("departments",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(160), nullable=False),
        sa.Column("head_employee_id", sa.Integer, unique=True),
        sa.Column("acting_head_employee_id", sa.Integer),
    )
    op.create_table("employees",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("department_id", sa.Integer, sa.ForeignKey("departments.id"), nullable=False),
        sa.Column("position_id", sa.Integer, sa.ForeignKey("positions.id"), nullable=False),
        sa.Column("full_name", sa.String(200), nullable=False),
        sa.Column("employment_status", sa.String(16), server_default="employed", nullable=False),
        sa.Column("availability_status", sa.String(16), server_default="working", nullable=False),
        sa.UniqueConstraint("id", "department_id", name="uq_employees_id_department"),
        sa.CheckConstraint("employment_status IN ('employed', 'dismissed')", name="ck_employment_status"),
        sa.CheckConstraint("availability_status IN ('working', 'on_leave', 'sick_leave')",
                           name="ck_availability_status"),
    )
    op.create_foreign_key("fk_departments_head_in_department", "departments", "employees",
                          ["head_employee_id", "id"], ["id", "department_id"])
    op.create_foreign_key("fk_departments_acting_head", "departments", "employees",
                          ["acting_head_employee_id"], ["id"])
    op.create_table("accounts",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("employee_id", sa.Integer, sa.ForeignKey("employees.id"), unique=True, nullable=False),
        sa.Column("login", sa.String(100), unique=True, nullable=False),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("is_active", sa.Boolean, server_default=sa.true(), nullable=False),
    )
    op.create_table("auth_sessions",
        sa.Column("id", sa.Uuid, primary_key=True),
        sa.Column("account_id", sa.Integer, sa.ForeignKey("accounts.id"), nullable=False),
        sa.Column("refresh_token_hash", sa.String(64), unique=True, nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True)),
    )
    op.create_index("uq_auth_sessions_active_account", "auth_sessions", ["account_id"],
                    unique=True, postgresql_where=sa.text("revoked_at IS NULL"))


def downgrade():
    op.drop_table("auth_sessions")
    op.drop_table("accounts")
    op.drop_constraint("fk_departments_acting_head", "departments", type_="foreignkey")
    op.drop_constraint("fk_departments_head_in_department", "departments", type_="foreignkey")
    op.drop_table("employees")
    op.drop_table("departments")
    op.drop_table("positions")
