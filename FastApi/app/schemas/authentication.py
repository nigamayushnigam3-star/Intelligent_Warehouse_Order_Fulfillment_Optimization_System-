from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Literal,List


# ADMIN REGISTRATION
class AdminRegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    organization_name: str = Field(min_length=2, max_length=150)
    admin_key: str = Field(min_length=6, max_length=6, description="6-digit admin registration key")


# CUSTOMER REGISTRATION
class CustomerRegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)

# STAFF REGISTRATION REQUEST
class StaffRegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(min_length=8)
    role_name: Literal[
        "Warehouse Manager",
        "Inventory Staff",
        "Order Fulfillment Staff"
    ]

# LOGIN REQUEST
class LoginRequest(BaseModel):
    email: EmailStr
    password: str


# LOGIN RESPONSE
class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    name: str
    email: EmailStr
    roles: List[str]


# USER RESPONSE
class UserResponse(BaseModel):
    user_id: int
    name: str
    email: EmailStr
    tenant_id: int | None = None
    roles: List[str]

    model_config = ConfigDict(from_attributes=True)

