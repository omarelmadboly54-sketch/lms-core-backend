from jose import JWTError,jwt
from datetime import datetime,timedelta
from app import models,oauth2,schemas,database
from fastapi import HTTPException,status,Depends
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from .config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")


SECRET_KEY=settings.SECRET_KEY
ALGORITHM =settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES =settings.ACCESS_TOKEN_EXPIRE_MINUTES

def create_access_token(data:dict):
    to_encode=data.copy()

    expire = datetime.utcnow()+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp":expire})

    encoded_jwt = jwt.encode(to_encode,SECRET_KEY,algorithm=ALGORITHM)

    return encoded_jwt


def verify_access_token(token: str, credentials_exception):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        id: str = payload.get("user_id")
        is_admin: bool = payload.get("is_admin", False)  
        
        if id is None:
            raise credentials_exception
        
     
        token_data = schemas.TokenData(user_id=id, is_admin=is_admin)

    except JWTError:
        raise credentials_exception
        
    return token_data

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "bearer"}
    )
       
   
    token_data = verify_access_token(token, credentials_exception)
    
    
    user = db.query(models.User).filter(models.User.id == token_data.user_id).first()
    
    if not user:
        raise credentials_exception

    return user

def get_current_admin_user(current_user: models.User = Depends(get_current_user)):

    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to perform this action. Admin role required."
        )
    return current_user


def super_admin(current_user:models.User = Depends(get_current_user)):
    if not current_user.is_superadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied.Superadmin role required"
        )
    return current_user
