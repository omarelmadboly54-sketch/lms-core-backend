from fastapi import APIRouter,Depends,HTTPException,status,Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import database,models,utils,oauth2,schemas
from datetime import datetime,timezone,timedelta
import random
from typing import Optional




router = APIRouter(
    tags=['authentication']
)

@router.post("/login",response_model=schemas.Token)
def login(user_credentials:OAuth2PasswordRequestForm = Depends(),db: Session = Depends(database.get_db)):

    user = db.query(models.User).filter(models.User.email==user_credentials.username).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid credentials"
        )
    
    if not utils.verify(user_credentials.password,user.password):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid credentials"
        )
    if user.must_change_password:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Verification was send to your email,password reset required"
        )
     
    token_payload = {"user_id":user.id,"is_admin":user.is_admin}
    access_token = oauth2.create_access_token(data=token_payload)

    return{"access_token":access_token,"token_type":"bearer"}


@router.put("/password")
def change_password(admin:schemas.Admin_changepassword,request:Request,db: Session = Depends(database.get_db)):

    

    user = db.query(models.User).filter(admin.email==models.User.email).first()
    

    db_otp = db.query(models.OTP).filter(models.OTP.email == admin.email,
                                          models.OTP.code == admin.code
    ).first()

   
    if user.is_admin == False:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="not allowed"
        )

    if not db_otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="invalid email or otp"
        )
    
    if datetime.now(timezone.utc) > db_otp.expires_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="code has expired"
        )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid credentials"
        )
    
    user.password = utils.hash(admin.new_password)
    user.must_change_password = False
    db.commit()

    return {"message":"password changed successfully"}






    








