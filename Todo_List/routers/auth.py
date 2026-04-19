# Authentication module for the project
# From our fastaip enviroment import fast api dependencies
# Every fast api app in the same project file is seperated from others when we have seperated FastAPI() example: main.py fast api app is different than auth.py fast api app so seperate port to run
# So to make all .py files use the same port and same single fast api instace
# we need to create router which is way for us to be able to have main file as root and then from main we have different routers to different files and instead of mulitple FastAPI() 
# we use it once inside main.py
# We use APIRouter to create a separate router for authentication related endpoints and allow us to route from main.py to auth.py
# Then include router in main.py to make it work and then we can run the app 
# Create routers file ---> move all routers inside ---> import APIRouter ---> include router in main.py
# For hashing passwords install passlib and specific version of bcrypt == 4.0.1 to avoid any errors
from fastapi import APIRouter, Depends, HTTPException, Path, Query
# Import BaseModel from pydantic to create data models for our database records
from pydantic import BaseModel, Field
from starlette import status
# Import Annotated
from typing import Annotated
# Import session from sqlalchemy
from sqlalchemy.orm import Session
# Import database table (Users)
from models import Users
# From our database configurations we import engine so we could connect with our database
from database import get_db
# For hashing passwords
from passlib.context import CryptContext
# For secure form and decoding JWT
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
# For professional tokens and errors of JWT
from jose import jwt, JWTError
# For token expiration
from datetime import timedelta, datetime, timezone

# Create object of router api
# Here we need to devide our endpoints with new title and prefix for this module in the swagger ui
router = APIRouter(
     prefix='/auth',
     tags=['auth']
)

# Hashing variable
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# Create secret keyand algorithm key for token so that we can generate JWT token
# Secret key could be anything you want just make it unique and long to make it hard to guess and generate token
# This is part of signature 
SECRET_KEY = "bb01fa676c65b7834c149831548f5f60"
# This is the header of JWT token
ALGORITHM = "HS256"

# This is for showing the button of authorize for swagger ui 
# tokenurl is the url or the endpoint the client should use to login and get token manually so it's the starting point for us so it is important to show proper ui
# Then after push the button popup appears and we put token manually then swagger store token and makes sure to include the token in the header of future requests
oauth2_bearer = OAuth2PasswordBearer(tokenUrl= "auth/token")

"""
Flow of work  (general flow)
Request through endpoints (GET, POST, PUT and DELETE method)
      │
      ▼
Depedency injection
      │
      ▼
get_db open session which manages database connection known that it is ORM session
      │
      ▼
Create session using db = SessionLocal() so we can connect and do actual operations on database
      │
      ▼
yield gives the session to end point and we pause execution
      │
      ▼
End point of works and gives results
      │
      ▼
Return results
      │
      ▼
Back to finally and close the database connection and finish the execution

"""


"""
Flow of work  (signup flow)
Request through POST endpoint to create new user
      │
      ▼
Validation of data using CreateUserRequest class
      │
      ▼      
db_dependency injection
      │
      ▼
get_db open session which manages database connection known that it is ORM session
      │
      ▼
Create session using db = SessionLocal() so we can connect and do actual operations on database
      │
      ▼
yield gives the session to end point and we pause execution
      │
      ▼
End point of works 
      │
      ▼
Hash password
      │
      ▼
Add new user to database
      │
      ▼      
Save it in database using commit
      │
      ▼      
Return confrimation of creating new user
      │
      ▼
Back to finally and close the database connection and finish the execution

"""

# Depends is dependency injection means in programming we do something before we execute something
# Don't forget to import Annotated from typing 
# Annotated helps us to create dependency injection
# Annotated[TYPE, METADATA] so parameter is session and get it throguh this dependency
db_dependency = Annotated[Session, Depends(get_db)]

# Validation class of users added to database
# When we need to add user to our ORM models then will passed to database
# Don't forget we will use POST method
# The difference between users class in models.py and this class that models.py contains the table itself (database) and here we create the records
class CreateUserRequest(BaseModel):
    # The functionality of this class is to validate the data that we will pass it
    # The inputs of the record
    # And for Add primary key to be true this will make it auto increment and unique for each record 
    # Add validation to our inputs
    # Don't forget to import Field from pydantic 
    # For string we use lenght
    email: str 
    username: str 
    first_name: str   
    last_name: str  
    password: str 
    role: str 
    # We don't have to pass is_active because it is true by default whenever user added

# Validation class for token
# Pydantics validation isn't only for inputs but also for ouputs to remove any extars ouputs
class Token(BaseModel):
      access_token: str
      token_type: str

# When we need to add new user (signup)
# Here 201 is equivelant to created and POST
@router.post("/create-user", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, user_request: CreateUserRequest):
    # We need to pass db parameter so that we connect with it at the end
    # First we got data --> validation (CreateUserRequest) --> Create User object we pass new user dictionary to ORM model (Users) --> save data in session --> commit it to database 
    # As the previous time the Book class was local database and the BookRequest was the validation class 
    # But here we will pass the data from the user_request class to the database class (ORM) and we will create new record in database
    # We won't use model_dump() to unpack the pairs as the input name is different than database column name
    # Known that pair (key: value) ---> then ** make it (column name = input value below each others) then search for column name inside database table columns
    # Input name is password but database column name is hashed_password so we won't use this trick or we get error
    # Instead we manually write column name of database and pass the value of input to it
    new_user = Users(
         email = user_request.email,
         username = user_request.username,
         first_name = user_request.first_name,
         last_name = user_request.last_name,
         role = user_request.role,
         # Hash password
         # Don't forget to import bcrypt_context from passlib.context
         hashed_password = bcrypt_context.hash(user_request.password),
    )
    # Add new todo to database
    # We don't add directly to database we add it to session first (ORM) and then commit to save it in database
    # .add() mean we store the new record in session and then we commit to save it in database realistically
    db.add(new_user)
    # Commit to save it in database
    db.commit()  
    return {"message": "User created successfully"}

"""
Flow of work  (token flow) 
Request through POST endpoint to login for access token
      │
      ▼
Login with username and password to get data through form_dependency which creates secure form
      │
      ▼      
db_dependency injection
      │
      ▼
get_db open session which manages database connection known that it is ORM session
      │
      ▼
Create session using db = SessionLocal() so we can connect and do actual operations on database
      │
      ▼
yield gives the session to end point and we pause execution
      │
      ▼
Match username and hashed password in database records (verify username and password) using authenticate_user function
      │
      ▼
End point of works and gives results
      │
      ▼
Authenticate user using authenicate_user function and return user or false if the username and password are correct
      │      
      ▼     
Pass user id and username to create_access_token function to create token at first time
      │ 
      ▼      
Authorize user 
      │ 
      ▼ 
Return JWT token 
      │
      ▼
Back to finally and close the database connection and finish the execution

"""
# We create dependency injection for form 
# Depends is dependency injection means in programming we do something before we execute something
# Don't forget to import Annotated from typing 
# Annotated helps us to create dependency injection
# Annotated[TYPE or LIBRARY, METADATA] so parameter is oauth2_password_request_form library and get it throguh this dependency
# OAuth2PasswordRequestForm library creates secure form with grant_type, username, password, client_id and client_secret
# You can access all these varaibels through this dependecy injection
form_dependency = Annotated[OAuth2PasswordRequestForm, Depends()]

# Create token extraction dependency
# It extracts token from the request header then pass it to get_current_user
token_dependency = Annotated[str, Depends(oauth2_bearer)]

# Authnicate user and return user or false if the username and password are correct
def authenticate_user(username: str, password: str, db):
      # Verify username first
      # Db is the session that we created to connect with database and do actual operations on it
      # Don't forget tablename.columnname to filter data
      # The filter function will lookup through all table rows to get the id and we know it is unique variable so as long as we get it you don't need to coninue searching so we use first() to stop searching after this
      # Here we validate with id
      user = db.query(Users).filter(Users.username == username).first()
      if not user:
            return False
      # Verify password
      # We hashed the entered password in form then compare it with hashed password in database (hashed_password)
      if not bcrypt_context.verify(password, user.hashed_password):
            return False
      # If both username and password are correct 
      return user

# Authorizer user 
# Here we create the token for first time login
def create_access_token(username: str, user_id:int, expires_delta: timedelta):
      # Create payload for token
      # We created header for token before with SECRET_KEY and ALGORITHM 
      # Add registered claim (sub), (exp) and public claims (id)
      # Here no private claims
      encode = {
            "sub": username,
            "id": user_id,
      }
      # Add expiration time to payload
      # Here the time of now and the extra time = total time 
      # So expiration will end after the elapsed time passed
      expired = datetime.now(timezone.utc) + expires_delta
      # Add exp to payload
      encode.update({"exp": expired})
      # return the token 
      # While academic explanations often break the JWT into separate steps for clarity
      # The library performs it as a single operation to produce the full JWT string
      # Return header.payload.signature (automaically generated by jwt library)
      # It's called .encode() because it's not only signature but also header and payload
      return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

# Verify & validate token
# It is whole another flow when you got token after first login
# We can use httpexception in function or endpoint
async def get_current_user(token: token_dependency):
      # To handle errors if the verification or validation got failed
      try:
          # Here we verify & validate token and return payload
          payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
          # Make sure about payload data if it returns as empty for any reason
          username: str = payload.get("sub")
          user_id: int = payload.get("id")  
          if username is None or user_id is None:
               # Extra validation
               # Raise http error
               raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Couldnot validate credentails.')
          return {'username': username, 'id': user_id}
      # Make sure it's JWT exception
      except JWTError:
           # Verification & validation got failed (temparing or expired)
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Couldnot validate credentails.')

                
          
# When we need to login for access token (token flow)
# We want some  special form using OAuth2PasswordRequestForm to pass username and password 
# It is special secure form and have it own portal on swagger where we can pass username and password 
# Don't forget to import OAuth2PasswordRequestForm from fastapi.security
# We add response_model so the official schema of the response
@router.post("/token", status_code=status.HTTP_200_OK, response_model=Token)
async def login_for_access_token(form_data: form_dependency, db: db_dependency):
      # Authentication phase
      # OAuth2PasswordRequestForm library creates secure form with grant_type, username, password, client_id and client_secret
      # All we need to return username and password from 
      # Verification step of username and password
      # Return user if verified and false if not verified
      user = authenticate_user(form_data.username, form_data.password, db)
      # Handle error of authentication 
      if not user:
            raise HTTPException(status_code=400, detail="Incorrect username or password")
      # Authorization phase
      token = create_access_token(user.username, user.id, expires_delta=timedelta(minutes=30))
      # No need to handle authorization error because if the user is authenticated then it is authorized to get token
      # First we create token --> return dict ---> response_model as filter = validation class (Token) ---> final response
      return {"access_token": token, "token_type": "bearer"}
