from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    name: str

    class Config:
        from_attributes = True


class MealCreate(BaseModel):
    name: str
    meal_time: str


class MealResponse(BaseModel):
    id: int
    name: str
    meal_time: str
    created_at: datetime

    class Config:
        from_attributes = True


class RecommendRequest(BaseModel):
    avoid_foods: Optional[str] = ""
    mood: Optional[str] = ""
