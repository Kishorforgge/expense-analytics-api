from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Data received during registration
class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# Data received during login
class UserLogin(BaseModel):
    email: EmailStr


# Data returned to the client
class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)