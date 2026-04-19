from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from starlette import status
import json
import os

app = FastAPI()

class Book:
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int

    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date

BOOKS_FILE = "books_data.json"

def save_books():
    with open(BOOKS_FILE, "w") as f:
        json_data = [book.__dict__ for book in BOOKS]
        json.dump(json_data, f, indent=4)

def load_books():
    if os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, "r") as f:
            data = json.load(f)
            return [Book(**book) for book in data]
    return [
        Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5, 2030),
        Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2030),
        Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome book!', 5, 2029),
        Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2028),
        Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2027),
        Book(6, 'HP3', 'Author 3', 'Book Description', 2, 2026)
    ]


class BookRequest(BaseModel):
    id: Optional[int] = Field(description='ID is not needed on create', default=None)
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    rating: int = Field(gt=-1, lt=6)
    published_date: int = Field(gt=1999, lt=2031)

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "A new book",
                "author": "A new author",
                "description": "A new description of a book",
                "rating": 5,
                'published_date': 2029
            }
        }
    }

BOOKS = load_books()

@app.get('/books', status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS

@app.get('/books/{book_id}', status_code=status.HTTP_200_OK)
async def read_book(book_id: int = Path(gt=0)):
    for book in BOOKS:
        if book.id == book_id:
            return book 
    raise HTTPException(status_code=404, detail='Books not found')

@app.get('/books/', status_code=status.HTTP_200_OK)
async def read_book_by_rating(rating: int = Query(gt=0, lt=6)):
    books_to_return = []
    for book in BOOKS:
        if book.rating == rating:
            books_to_return.append(book)
    if len(books_to_return) > 0:
        return books_to_return
    raise HTTPException(status_code=404, detail='Books not found')

@app.get('/books/bookdate/{published_date}', status_code=status.HTTP_200_OK)
async def read_book_by_date(published_date: int = Path(gt=1999, lt=2031)):
    books_to_return = []
    for book in BOOKS:
        if book.published_date == published_date:
            books_to_return.append(book)
    if len(books_to_return) > 0:
        return books_to_return
    raise HTTPException(status_code=404, detail='Books not found')

@app.get('/books/bookdatequery/', status_code=status.HTTP_200_OK)
async def read_book_by_date(date: int = Query(gt=1999, lt=2031)):
    books_to_return = []
    for book in BOOKS:
        if book.published_date == date:
            books_to_return.append(book)
    if len(books_to_return) > 0:
        return books_to_return
    raise HTTPException(status_code=404, detail='Books not found') 

@app.post('/books/createbook', status_code=status.HTTP_201_CREATED)
async def create_book(new_book: BookRequest):
    new_book = Book(**new_book.model_dump())
    BOOKS.append(find_book_id(new_book))
    save_books()
    return {"Message": "Book created", "Data": new_book}

def find_book_id(book: Book):
    # Ternary operator
    # BOOKS[-1].id + 1 if Len(Boooks) > 1 else book.id = 1
    # validate the lenght of books to make sure we add to the last or we intialize
    if len(BOOKS) > 0:
        # Last BOOKS id + 1
        # We overriding whatever wring id we get
        book.id = BOOKS[-1].id + 1
    else:
        # Intialize id with 1
        book.id = 1
    # Return the book object with correct id    
    return book        

@app.put('/books/updatebook', status_code=status.HTTP_204_NO_CONTENT)

async def update_book(update_book: BookRequets):
    # First we got data --> validation (Book Request) --> search by id
    # We validate even in update or PUT so not wasting time
    # We pass dictionary to update partially or fully 
    # We use the same default schema as POST prevoius function
    book_changed = False
    for i in range(len(BOOKS)):
        # Loop over list of lists and validation will be by the unique value which is id
        # For update and delete id is mandatory to find the deisred distination
        # Without id no process happen
        if BOOKS[i].id == update_book.id :
            # We convert the Pydantic request to the Book class object
            BOOKS[i] = Book(**update_book.model_dump())
            book_changed = True
            save_books() # Persistence: Save to JSON
            # This won't be shown cause 402 return NO_CONTENT
            return {"Message": "Book updated", "Data": update_book}
        
    if book_changed == False:
        # Validate data and raise error that happen when no update_book is not updated
        # No valide book_id 
        raise HTTPException(status_code=404, detail='Book not found')

@app.delete('/books/deletebook/{book_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: int = Path(gt=0)):
    book_changed = False
    for i in range(len(BOOKS)):
        # Loop over list of lists and validation will be by the unique value which is id
        if BOOKS[i].id == book_id:
            # Delete dictionary from list
            deleted_data = BOOKS.pop(i)
            book_changed = True
            save_books() 
            # This won't be shown cause 402 return NO_CONTENT
            return {"Message": "Book deleted", "Deleted Data": deleted_data}

    if book_changed == False:
        # Validate data and raise error that happen when no book_id is not deleted  
        # No valide book_id
        raise HTTPException(status_code=404, detail='Book not found')