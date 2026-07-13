from fastapi import FastAPI,APIRouter
from routers import users,auth,books,progress


app = FastAPI()


app.include_router(users.router)
app.include_router(auth.router)
app.include_router(books.router)
app.include_router(progress.router)


@app.get("/")
def home():
    return {"message":"Welcome Back To Our Library"}

