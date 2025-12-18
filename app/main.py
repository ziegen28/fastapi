import os
from fastapi import FastAPI, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from dotenv import load_dotenv

from .database import Base, engine, get_db
from .schemas import BookCreate, BookUpdate, BookResponse
from .crud import create_book, get_all_books, get_book_by_id, update_book, delete_book
from .rediscache import get_cache, set_cache, clear_cache,rate_limit

load_dotenv()
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Library Management System")

RATE_LIMIT_COUNT = int(os.getenv("RATE_LIMIT_COUNT"))
RATE_LIMIT_PERIOD = int(os.getenv("RATE_LIMIT_PERIOD"))  # seconds

# ----------------- ROUTES -----------------
@app.post("/books", response_model=BookResponse)
def add_book(request: Request, book: BookCreate, db: Session = Depends(get_db)):
    rate_limit(f"rate:{request.client.host}", RATE_LIMIT_COUNT, RATE_LIMIT_PERIOD)
    clear_cache("books")
    return create_book(db, book)

@app.get("/books", response_model=list[BookResponse])
def list_books(request: Request, db: Session = Depends(get_db)):
    rate_limit(f"rate:{request.client.host}", RATE_LIMIT_COUNT, RATE_LIMIT_PERIOD)
    cached = get_cache("books")
    if cached:
        return cached
    books = get_all_books(db)
    data = [BookResponse.from_orm(b).dict() for b in books]
    set_cache("books", data)
    return data

@app.get("/books/{book_id}", response_model=BookResponse)
def get_book(request: Request, book_id: int, db: Session = Depends(get_db)):
    rate_limit(f"rate:{request.client.host}", RATE_LIMIT_COUNT, RATE_LIMIT_PERIOD)
    book = get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@app.put("/books/{book_id}", response_model=BookResponse)
def edit_book(request: Request, book_id: int, book: BookUpdate, db: Session = Depends(get_db)):
    rate_limit(f"rate:{request.client.host}", RATE_LIMIT_COUNT, RATE_LIMIT_PERIOD)
    updated = update_book(db, book_id, book)
    if not updated:
        raise HTTPException(status_code=404, detail="Book not found")
    clear_cache("books")
    return updated

@app.delete("/books/{book_id}")
def remove_book(request: Request, book_id: int, db: Session = Depends(get_db)):
    rate_limit(f"rate:{request.client.host}", RATE_LIMIT_COUNT, RATE_LIMIT_PERIOD)
    deleted = delete_book(db, book_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Book not found")
    clear_cache("books")
    return {"message": "Book deleted successfully"}
