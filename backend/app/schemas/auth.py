
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    full_name: str = Field(min_length=2, max_length=150)
    address: str = Field(min_length=5, max_length=500)
    city: str = Field(min_length=2, max_length=100)

    diet: Literal["veg", "nonveg", "jain", "eggetarian"] = "veg"
    allergens: list[str] = Field(default_factory=list)
    default_budget: int = Field(default=500, gt=0)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str = Field(min_length=1, max_length=100)
    budget: int = Field(default=500, gt=0)


class TokenResponse(BaseModel):
    token: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ProfileResponse(BaseModel):
    full_name: str | None
    address: str | None
    city: str
    diet: str
    allergens: list[str]
    default_budget: int
