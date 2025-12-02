from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class DesignBase(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    style: Optional[str] = "uploaded"
    image_url: Optional[str]
    ai_result_url: Optional[str] = None

class DesignCreate(DesignBase):
    pass

class Design(DesignBase):
    id: int
    owner_id: int
    created_at: datetime
    class Config:
        orm_mode = True

class UserBase(BaseModel):
    username: str
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_verified: bool = False
    designs: List[Design] = []
    class Config:
        orm_mode = True
