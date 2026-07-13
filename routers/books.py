from fastapi import APIRouter,Depends,HTTPException,status,Query
from app import schemas,models,oauth2,database
from sqlalchemy.orm import Session
import secrets
from typing import Optional
from sqlalchemy import or_,cast,String


router = APIRouter(
    prefix=("/books"),
    tags=['books']
)


@router.get("/",response_model=list[schemas.Get_books_Response])
def get_books(db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_user),
              limit:int = Query(default=5,ge=1,le=100),offset:int = Query(default=0,ge=0),search :Optional[str] = ""):
    all_books = db.query(models.Book).filter(or_(models.Book.title.icontains(search),models.Book.category.icontains(search),cast(models.Book.total_pages,String).icontains(search))).limit(limit).offset(offset).all()

    return all_books

@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.Createbooks_Response)
def create_books(book:schemas.Create_books,db: Session = Depends(database.get_db),current_user:models.User = Depends(oauth2.get_current_admin_user)):
    
    
    existing_book = db.query(models.Book).filter(models.Book.title  == book.title,models.Book.category ==book.category).first()

    if existing_book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"message":"book is already exist"}

        )
    clean_title = "".join(book.title.split())
    prefix = clean_title[:3].upper()

    if len(prefix)<3:
        prefix = prefix.ljust(3,'x')
            

    random_number = secrets.randbelow(9000) + 1000

    custom_id= f"{prefix}--{random_number}"


    new_book = models.Book(id = custom_id,created_by=current_user.id,**book.model_dump(mode="json"))

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return new_book


@router.get("/{id}",response_model=schemas.Get_onebook_Response)
def get_one_book(id:str,db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_user)):
    
    book = db.query(models.Book).filter(models.Book.id==id).first()

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found"
        )
    
    return book


@router.delete("/{id}",status_code=status.HTTP_204_NO_CONTENT)
def delete_book(id:str,db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_admin_user)):
 
    book = db.query(models.Book).filter(models.Book.id == id).first()
    
    if not book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="no book with this id"
        )
       
    
    if  book.created_by != current_user.id and not current_user.is_superadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to delete another admin's book"
        )
    
    db.delete(book)
    db.commit()

    return None

@router.put("/{id}",response_model=schemas.Updatebook_Respone)
def update_book(id:str,book:schemas.Update_book,db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_admin_user)):

    
    existing_book = db.query(models.Book).filter(models.Book.id ==id).first()

    if not existing_book :
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found"
        )


    if existing_book.created_by !=current_user.id and not current_user.is_superadmin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=" not authorized "
        )

    if book.title and book.title != existing_book.title:
        existing_title = db.query(models.Book).filter(models.Book.title == book.title).first()

        if existing_title:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="title already exist"
            )

    updated_book = book.model_dump(exclude_unset=True)
    for key, value in updated_book.items():
        setattr(existing_book, key, value)

    db.commit()
    db.refresh(existing_book)

    return existing_book
