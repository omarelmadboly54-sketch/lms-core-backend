from fastapi import APIRouter,Depends,HTTPException,status
from app import models,schemas,oauth2,database
from sqlalchemy.orm import Session


router = APIRouter(
    prefix=("/progress"),
    tags=['progress']
)

@router.get("/",response_model=list[schemas.Getprogres_Response])
def get_progress(db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_user)):

    my_progress = db.query(models.Progress.book_id,
        models.Progress.status,
        models.Book.title.label("title")).join(
        models.Book, models.Progress.book_id == models.Book.id).filter(models.Progress.user_id == current_user.id).all()

    return my_progress




@router.post("/",status_code=status.HTTP_201_CREATED,response_model=schemas.Userprogress_Response)
def create_progress(user:schemas.Createuser_progress,db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_user)):

    existing_book= db.query(models.Book).filter(models.Book.title == user.title,models.Book.category == user.category).first()
    
    if not existing_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="book not found"
        )


    existing_progress = db.query(models.Progress).filter(models.Progress.user_id == current_user.id,models.Progress.book_id== existing_book.id).first()

    if existing_progress:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already started this book. Please use the update endpoint to change your page number."
        )
    
    
    if user.current_page > existing_book.total_pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail= f"Invalid page number. Your current page cannot exceed the book's total pages:{existing_book.total_pages}"
        )


    calculated_status = ""


    if user.current_page == 0:
        calculated_status ="To Read"
    
    elif 0 < user.current_page < existing_book.total_pages:
        calculated_status =  "Reading"
    
    elif user.current_page == existing_book.total_pages:
        calculated_status =  "Completed"
    
    
    new_progress =models.Progress(
        user_id = current_user.id,
        book_id = existing_book.id, 
        current_page = user.current_page,
        status = calculated_status
    )



    db.add(new_progress)
    db.commit()
    db.refresh(new_progress)
    return new_progress
     


@router.put("/",response_model=schemas.Updateprogress_Response,status_code=status.HTTP_201_CREATED)
def update_progress(user:schemas.Update_progress,db: Session = Depends(database.get_db),current_user:models.User=Depends(oauth2.get_current_user)):

    existing_book = db.query(models.Book).filter(models.Book.title == user.title).first()
    if not existing_book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )


    existing_progress = db.query(models.Progress).filter(models.Progress.user_id == current_user.id,models.Progress.book_id == existing_book.id).first()

    if not existing_progress:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="this book isn't added to your progress"
        )
    
    if user.current_page > existing_book.total_pages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail= f"Invalid page number. Your current page cannot exceed the book's total pages:{existing_book.total_pages}"
        )


    calculated_status = ""


    if user.current_page == 0:
        calculated_status ="To Read"
    
    elif 0 < user.current_page < existing_book.total_pages:
        calculated_status =  "Reading"
    
    elif user.current_page == existing_book.total_pages:
        calculated_status =  "Completed"
    
    
    existing_progress.previous_page = existing_progress.current_page
    existing_progress.current_page = user.current_page
    existing_progress.status = calculated_status

    db.commit()
    db.refresh(existing_progress)

    existing_progress.title = existing_book.title

    return existing_progress

    
