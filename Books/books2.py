# From our fastaip enviroment import fast api dependencies
from fastapi import FastAPI, Path, Query, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from starlette import status
import json
import os

# Create object of fast api
app = FastAPI()

# Create class books 
class Book:
    # This is hint of data types and it is useful for debbing, reading code and auto complete it through IDE
    # id is unique value for each book
    id: int
    title: str
    author: str
    description: str
    rating: int
    published_date: int

    # Intilialization    
    def __init__(self, id, title, author, description, rating, published_date):
        self.id = id
        self.title = title
        self.author = author
        self.description = description
        self.rating = rating
        self.published_date = published_date

BOOKS_FILE = "books_data.json"

def save_books():
    # Helper to save the current BOOKS list to JSON file
    with open(BOOKS_FILE, "w") as f:
        json_data = [book.__dict__ for book in BOOKS]
        json.dump(json_data, f, indent=4)

def load_books():
    # Helper to load data from JSON file or use default list
    if os.path.exists(BOOKS_FILE):
        with open(BOOKS_FILE, "r") as f:
            data = json.load(f)
            return [Book(**book) for book in data]
    # Default list if no file exists
    return [
        Book(1, 'Computer Science Pro', 'codingwithroby', 'A very nice book!', 5, 2030),
        Book(2, 'Be Fast with FastAPI', 'codingwithroby', 'A great book!', 5, 2030),
        Book(3, 'Master Endpoints', 'codingwithroby', 'A awesome book!', 5, 2029),
        Book(4, 'HP1', 'Author 1', 'Book Description', 2, 2028),
        Book(5, 'HP2', 'Author 2', 'Book Description', 3, 2027),
        Book(6, 'HP3', 'Author 3', 'Book Description', 2, 2026)
    ]


# Create validation check if it is okey we pass it as book object
# Don't forget to use pydantics for validation
# Don't forget to import pydantics and BaseModel
class BookRequets(BaseModel):
    # Put all paramters got validated
    # Add some validation criteria for fields and casting   
    # The excat like Book
    # For id we can make it optional as user can't know about it and later we put it with validation
    # We should make it None in the newer version in pydantic like deafult value
    # Don't forget to import Field
    # We gonna pass it for delete or update later on
    # This class control what passed to Book class after validation
    # We can discription in schema with deafult value here
    id: Optional[int] = Field(description='ID is not needed on create', default=None)
    # For string we use lenght
    title: str = Field(min_length=3)
    author: str = Field(min_length=1)
    description: str = Field(min_length=1, max_length=100)
    # For numbers we use range greather than and less than ] -1, 6 [
    rating: int = Field(gt=-1, lt=6)
    # Here validation od date will be years and will be within range from 2000 to 2030
    # We use range greather than and less than ] 1999, 2031 [
    published_date: int = Field(gt=1999, lt=2031)

    # Edit the schema of the class default value in swagger ui as swagger ui see this class first because the type of argument of create_book function is this class
    # model config --> josn schema --> example --> default values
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

# List of books which is a list of Book class objects
BOOKS = load_books()

# When we need to return all books info
# Adjust the status response after each succeful api endpoint
# Don't forget from starlette import status
# Known that 2xx is successfull while 200 is ok and 201, 201 with POST while creating entity and 2014 with PUT while no entity created
@app.get('/books', status_code=status.HTTP_200_OK)
async def read_all_books():
    return BOOKS

# When we need specific info for excat book id based on user input we use dynamic paramter
@app.get('/books/{book_id}', status_code=status.HTTP_200_OK)
async def read_book(book_id: int = Path(gt=0)):
    # Don't forget to validate dynamic paramter path using Path library
    # The range starts at 1 as validation structure built in find_book_id()
    # Validation of path wether it is dynamic or query the same as the validation itself for data you are looking for
    # Here book id is unique so just one dictionary return unlike category and author could be repeated
    for book in BOOKS:
        if book.id == book_id:
            return book 
    # Validate data and raise error that happen when book_id is not valid and not found at same time
    # So wether we are 0 or less or not found --> the same result it is not valid   
    raise HTTPException(status_code=404, detail='Books not found')

# When we need specific info for excat book category based on user input we use query paramters
# It won't interfer with the previous endpoint as it is also /books/{book_id} because here it is query paramert and there was dynamic paramter
@app.get('/books/', status_code=status.HTTP_200_OK)
async def read_book_by_rating(rating: int = Query(gt=0, lt=6)):
    # Don't forget to validate query paramter path using Query library
    # The range of rating is between 1 and 5
    # Here book rating could be repeated so we make list to store all books related to category
    books_to_return = []
    for book in BOOKS:
        if book.rating == rating:
            # Add the whole related dictionary to list which matches the query 
            books_to_return.append(book)
    if len(books_to_return) > 0:
        return books_to_return
    # Validate data and raise error that happen when rating not valid  
    # Don't forget to import HTTPException
    raise HTTPException(status_code=404, detail='Books not found')

# When we need specific info for excat book id based on user input we use dynamic paramter
@app.get('/books/bookdate/{published_date}', status_code=status.HTTP_200_OK)
async def read_book_by_date(published_date: int = Path(gt=1999, lt=2031)):
    # Here book date could be repeated so we make list to store all books related to category
    books_to_return = []
    for book in BOOKS:
        # Add the whole related dictionary to list which matches the dynamic paramter
        if book.published_date == published_date:
            books_to_return.append(book)
    if len(books_to_return) > 0:
        return books_to_return
    # Validate data and raise error that happen publised_date is not valid  
    # Don't forget to import HTTPException
    raise HTTPException(status_code=404, detail='Books not found')

# When we need specific info for excat book id based on user input we use query paramter
@app.get('/books/bookdatequery/', status_code=status.HTTP_200_OK)
async def read_book_by_date(date: int = Query(gt=1999, lt=2031)):
    # Here book date could be repeated so we make list to store all books related to category
    books_to_return = []
    for book in BOOKS:
        # Add the whole related dictionary to list which matches the dynamic paramter
        if book.published_date == date:
            books_to_return.append(book)
    if len(books_to_return) > 0:
        return books_to_return
    # Validate data and raise error that happen when date is not valid    
    # Don't forget to import HTTPException
    raise HTTPException(status_code=404, detail='Books not found') 

"""
For testing
# When we need to add new book
@app.post('/books/createbook')
# Don't forget to import Body() to get addintional data
async def create_book(new_book = Body()):
        # Here no valiation happen
        BOOKS.append(new_book)
        return {"Message": "Book created", "Data": new_book}
"""

# When we need to add new book
# Here 201 is equivelant to created and POST
@app.post('/books/createbook', status_code=status.HTTP_201_CREATED)
# Don't forget to use pydantics for validation 
# Make the validation class of bydantics as explicit casting 
# It is just the type of argument
async def create_book(new_book: BookRequets):
    # First we got data --> validation (Book Request) --> Create Book object we pass new book dictionary --> validate id
    # mode.dump() is used to unpack these pairs
    new_book = Book(**new_book.model_dump())
    # Validate id (partially validation to new_book object)
    BOOKS.append(find_book_id(new_book))
    save_books() # Persistence: Save to JSON
    return {"Message": "Book created", "Data": new_book}

# We need to make our new id in the list to be higher than the last id 
# As we work in chronological order
# Pass the new book object and force the id of the new book object to be the last id + 1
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

# When we need to update book 
# Here 204 is equivelant to updated and PUT (no content to return)
@app.put('/books/updatebook', status_code=status.HTTP_204_NO_CONTENT)
# Don't forget to use pydantics for validation 
# Make the validation class of bydantics as explicit casting 
# It is just the type of argument
# The same as create but it is creation on already content created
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

# When we need to add delete book 
# Here 204 is equivelant to deleted and DELETE (no content to return)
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