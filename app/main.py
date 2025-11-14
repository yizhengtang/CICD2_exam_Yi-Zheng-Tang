# app/main.py
from typing import Optional

from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Response
from pydantic import BaseModel, ConfigDict, EmailStr, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import engine, SessionLocal
from app.models import Base, AuthorDB, BookDB
from app.schemas import AuthorCreate, AuthorRead, BookCreate, BookRead
#from app.schemas import 

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup (dev/exam). Prefer Alembic in production.
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(lifespan=lifespan)

def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except:
        db.rollback()
        raise
    finally:
        db.close()

def commit_or_rollback(db : Session, error_msg : str):
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code = 409, detail = error_msg)


# ---- Health ----
@app.get("/health")
def health():
    return {"status": "ok"}

#Create a new author
@app.post("/api/authors", response_model = AuthorRead, status_code = status.HTTP_201_CREATED)
def add_author(payload:AuthorCreate, db : Session = Depends(get_db)):
    author = AuthorDB(**payload.model_dump())
    db.add(author)
    commit_or_rollback(db, "Author email already exists")
    db.refresh(author)
    return author

#List authors
@app.get("/api/authors", response_model = list[AuthorRead], status_code = status.HTTP_200_OK)
def list_authors(db: Session = Depends(get_db)):
    stmt = select(AuthorDB).order_by(AuthorDB.id)
    return db.execute(stmt).scalars().all()

#Get author by author id
@app.get("/api/authors/{id}", response_model = AuthorRead, status_code = status.HTTP_200_OK)
def get_author_by_id(id : int, db : Session = Depends(get_db)):
    author = db.get(AuthorDB, id)
    if not author:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, details = "Author not found")
    return author

#Full replace author
@app.put("/api/authors/{id}", response_model = AuthorRead, status_code = status.HTTP_200_OK)
def full_update_author(id : int, updatedAuthor : AuthorCreate, db : Session = Depends(get_db)):
    result = (db.query(AuthorDB).filter(AuthorDB.id == id).update(updatedAuthor.model_dump()))
    if not result:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, details = "Author not found")
    
    commit_or_rollback(db, "Author email already exists")
    author = db.get(AuthorDB, id)
    return author

#Partial replace author
@app.patch("/api/authors/{id}", response_model = AuthorRead, status_code = status.HTTP_200_OK)
def partial_update_author(id : int, partial_author_update : dict, db : Session = Depends(get_db)):
    result = (db.query(AuthorDB).filter(AuthorDB.id == id).update(partial_author_update))
    if not result:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, details = "Author not found")
    
    commit_or_rollback(db, "Author email already exists")
    author = db.get(AuthorDB, id)
    return author

#Delete author
@app.delete("/api/authors/{id}", status_code = 204)
def delete_author(id : int, db : Session = Depends(get_db)) -> Response:
    author = db.get(AuthorDB, id)
    if not author:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, details = "Author not found")
    
    db.delete(author)
    db.commit()
    return response(status_code = status.HTTP_204_NO_CONTENT)

#Create books
@app.post("/api/books", response_model = BookRead, status_code = status.HTTP_201_CREATED)
def add_book(book : BookCreate, db : Session = Depends(get_db)):
    author = db.get(AuthorDB, book.author_id)
    if not author:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, details = "Author not found")
    book = BookDB(title = book.name, pages = book.pages, author_id = book.author_id)
    db.add(book)
    commit_or_rollback(db, "Book creation failed")
    db.refresh(book)
    return book

#Get list of books
@app.get("/api/books", response_model = list[BookRead], status_code = status.HTTP_200_OK)
def list_books(db: Session = Depends(get_db)):
    stmt = select(BookDB).order_by(BookDB.id)
    return db.execute(stmt).scalars().all()

#Get book by id
@app.get("/api/books/{id}", response_model = BookRead, status_code = status.HTTP_200_OK)
def get_book_by_id(id : int, db : Session = Depends(get_db)):
    book = db.get(BookDB, id)
    if not book:
        raise HTTPException(status_code = status.HTTP_404_NOT_FOUND, details = "Book not found")
    return book