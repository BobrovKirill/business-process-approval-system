from pydantic import BaseModel, ConfigDict, Field


class LoginRequest(BaseModel):
    login: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=512)


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class IntrospectRequest(BaseModel):
    token: str


class Introspection(BaseModel):
    active: bool
    employee_id: int | None = None


class EmployeeProfile(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: int
    full_name: str
    department_id: int
    department_name: str
    position_name: str


class EmployeeSelection(BaseModel):
    employee_ids: list[int]
