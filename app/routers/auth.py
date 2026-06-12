from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from app.models.base import get_db
from app.models.models import Users
from app.schemas.schemas import SignupRequest,SigninRequest,TokenResponse
from app.auth.auth import hash_password,verify_password,create_access_token

router=APIRouter(prefix="/auth",tags=["authentication"])

@router.post("/signup",status_code=201)
def signup(body:SignupRequest, db:Session=Depends(get_db)):
    if db.query(Users).filter(Users.email==body.email).first():
        raise HTTPException(status_code=400,detail="email already registered")
    
    user =Users(
        email=body.email,
        password=hash_password(body.password),
        display_name=body.display_name,
        
    )
    db.add(user)
    db.commit()
    return{"message":"Account created"}

@router.post("/signin",response_model=TokenResponse)
def signin(body:SigninRequest,db:Session=Depends(get_db)):
    user=db.query(Users).filter(Users.email==body.email).first()
    if not user or not verify_password(body.password,user.password):
        raise HTTPException(status_code=401,detail="Invalid credentials")

    token=create_access_token(str(user.id))
    return TokenResponse(access_token=token,token_type="bearer")
