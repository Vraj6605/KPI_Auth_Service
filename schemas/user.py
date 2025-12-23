from pydantic import BaseModel, EmailStr, ConfigDict


# Pydantic Model : Before User Registration
class UserRegisterSchema(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str


# Pydantic Model : After user Registration Response of API
class UserRegisterResponseSchema(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str

    model_config = ConfigDict(from_attributes=True)


# Pydantic Model : Login API Payload
class UserLoginSchema(BaseModel):
    email: EmailStr
    password: str


# Pydantic Model: Refresh Token Schema
class LoggoutSchema(BaseModel):
    refresh_token: str