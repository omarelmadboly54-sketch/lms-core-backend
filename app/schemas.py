from pydantic import BaseModel,EmailStr
from datetime import datetime
from typing import Optional
from enum import Enum

class Book_category(str,Enum):
    FICTION = "Fiction"
    SCIENCE = "Science"
    ENGINEERING = "Engineering"
    HISTORY = "History"
    BIOLOGY = "Biology"


class Book_Creator(BaseModel):
    username:str
    model_config = {
        "from_attributes": True
    }

class Usercreate(BaseModel):
    email:EmailStr
    password:str

class Usercreate_Response(BaseModel):
    id:int
    email:EmailStr
    username:str 
    is_active:bool
    created_at:datetime

    model_config = {
        "from_attributes": True
    }



class Specificuser_Response(BaseModel):
    id:int
    username:str

class Token(BaseModel):
    access_token:str
    token_type:str


class TokenData(BaseModel):
    user_id:Optional[int] = None
    is_admin:Optional[bool] = None


class Admincreate_Response(BaseModel):
    is_admin:bool = True
    must_change_passwprd:bool = True
    class config:
        from_attributes = True


class Userchange_passsword(BaseModel):
    email:EmailStr
    old_password : str
    new_password: str

class Admin_changepassword(BaseModel):
    email:EmailStr
    code:int
    new_password:str

class Get_books_Response(BaseModel):
    title:str
    description:str
    category:str
    total_pages:int
    
    model_config = {
        "from_attributes": True
    }

class Create_books(BaseModel):
    title:str
    description:str
    category:Book_category
    total_pages : int

class Createbooks_Response(BaseModel):
    id:str
    title: str
    
class Get_onebook_Response(Create_books):
    creator:Book_Creator


class Update_book(BaseModel):
    title:Optional[str] = None
    description:Optional[str] = None
    category:Optional[Book_category] = None

class Updatebook_Respone(Create_books):
    pass


class Reading_status(str,Enum):
    TO_READ = "To Read"
    READING = "Reading"
    COMPLETED = "Completed"


class Createuser_progress(BaseModel):
    title:str
    category:str
    current_page : int = 0


class Book_title(BaseModel):
    title : str
    model_config = {
        "from_attributes": True
    }


class  Userprogress_Response(BaseModel):
    user_id : int
    book_id : str
    book: Book_title
    current_page : int 
    status : Reading_status
    class Config:
        from_attributes = True


class Getprogres_Response(BaseModel):
    book_id:str
    title : str
    status: Reading_status


class Update_progress(BaseModel):
    title:str
    current_page:int


class Updateprogress_Response(Update_progress):
    previous_page : int
