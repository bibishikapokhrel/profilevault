import uuid
from pydantic import BaseModel

class SignupRequest(BaseModel):
    email:str
    password:str
    display_name:str

class SigninRequest(BaseModel):
    email:str
    password:str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str="bearer"

class UserResponse(BaseModel):
    id: uuid.UUID
    email: str
    display_name: str
    profile_photo_url: str | None = None

class UpdateProfileRequest(BaseModel):
    display_name:str
    
    model_config = {"from_attributes":True}