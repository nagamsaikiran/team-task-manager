from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List
from app.schemas.user import UserOut
from app.schemas.enums import Role


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)


class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=5000)


class MemberAdd(BaseModel):
    email: EmailStr
    role: Role = Role.member

    model_config = {"use_enum_values": True}


class MemberOut(BaseModel):
    id: int
    user: UserOut
    role: str

    model_config = {"from_attributes": True}


class ProjectOut(BaseModel):
    id: int
    name: str
    description: Optional[str]
    owner_id: int
    created_at: datetime
    members: List[MemberOut] = []

    model_config = {"from_attributes": True}
