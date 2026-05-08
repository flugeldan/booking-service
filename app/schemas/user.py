from pydantic import BaseModel, EmailStr, ConfigDict
from datetime import datetime
from typing import Optional
class UserResponse(BaseModel):
    id: int 
    email: EmailStr

    first_name: str 
    last_name: str

    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserUpdate(BaseModel):

    email: Optional[EmailStr] = None

    first_name: Optional[str] = None
    last_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

    
