from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.orm import Session
from app import schemas,models,database,utils,oauth2
import random
from datetime import datetime,timedelta,timezone


router = APIRouter(
    prefix=("/users"),
    tags=["users"]
)

@router.post("/admin",status_code=status.HTTP_201_CREATED,response_model=schemas.Admincreate_Response)
def create_admin(user:schemas.Usercreate,db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.super_admin)):
    existing_admin=db.query(models.User).filter(models.User.email==user.email).first()

    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"user with email:{user.email} is already existed"
        )

    hashed_password = utils.hash(user.password)
    email_prefix = user.email.split('@')[0]
    random_suffix = random.randint(1000, 9999)
    generated_username = f"{email_prefix}{random_suffix}"

    user_data = user.model_dump()

    user_data["password"] = hashed_password
    user_data["username"] = generated_username
    user_data["is_admin"] = True
    user_data["must_change_password"] = True 
    new_admin=models.User(**user_data)
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin) 
   
    
    generated_code = str(random.randint(100000,999999))
    expiration_time = datetime.now(timezone.utc) + timedelta(hours=24)
    new_otp = models.OTP(
            email = user.email,
            code = generated_code,
            expires_at = expiration_time
        )
    db.add(new_otp)
    db.commit()
      
    return new_admin



@router.get("/",response_model=list[schemas.Usercreate_Response])
def all_users(db: Session = Depends(database.get_db),current_user:models.User = Depends(oauth2.get_current_admin_user)):
    all_users=db.query(models.User).all()

    return all_users


@router.post("/",response_model=schemas.Usercreate_Response,status_code=status.HTTP_201_CREATED)
def create_user(user:schemas.Usercreate,db: Session = Depends(database.get_db)):
    
    users = db.query(models.User).filter(models.User.email == user.email).first()

    if users:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"User with email : {user.email} is already registered")
    

    hashed_password = utils.hash(user.password)

    email_prefix = user.email.split('@')[0]
    random_suffix = random.randint(1000, 9999)
    generated_username = f"{email_prefix}{random_suffix}"

    user_data = user.model_dump()

    user_data["password"] = hashed_password
    user_data["username"] = generated_username
    
    new_user = models.User(**user_data)

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    
    return(new_user)




@router.put("/password",status_code=status.HTTP_200_OK)
def change_password(user:schemas.Userchange_passsword,db: Session = Depends(database.get_db),current_user:models.User = Depends(oauth2.get_current_user)):

    db_user = db.query(models.User).filter(models.User.id == current_user.id).first()

    
    if not current_user.email == user.email:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid credentials"

        )
    
    
    
    
    if not utils.verify(user.old_password,db_user.password):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="invalid credentials"
        )
    
    new_password = utils.hash(user.new_password)

    db_user.password=new_password
    db_user.must_change_password = False
    db.add(db_user)
    db.commit()

    return{"message":"your password changed successfully"}


@router.get("/{id}",response_model=schemas.Specificuser_Response)
def find_user(id:int,db: Session = Depends(database.get_db),current_user:models.User = Depends(oauth2.get_current_admin_user)):
    user=db.query(models.User).filter(models.User.id ==id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"user with id : {id} doesnot exist")

    return user

@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_user(id:int,db: Session = Depends(database.get_db),current_user:models.User = Depends(oauth2.get_current_admin_user)):
    user=db.query(models.User).filter(models.User.id==id).first()

    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"user with this id : {id} doesnot exist")
    

    if id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"admin user can't be deleted "
        )
    
    
    db.delete(user)
    db.commit()
    return










    







