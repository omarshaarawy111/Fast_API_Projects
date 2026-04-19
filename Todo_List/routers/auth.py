from fastapi import APIRouter, Depends, HTTPException, Path, Query

from pydantic import BaseModel, Field

from starlette import status

from typing import Annotated

from sqlalchemy.orm import Session

from models import Users

from database import get_db

from passlib.context import CryptContext

from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer

from jose import jwt, JWTError

from datetime import timedelta, datetime, timezone

router = APIRouter(

     prefix='/auth',

     tags=['auth']

)

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SECRET_KEY = "bb01fa676c65b7834c149831548f5f60"

ALGORITHM = "HS256"

oauth2_bearer = OAuth2PasswordBearer(tokenUrl="auth/token")

db_dependency = Annotated[Session, Depends(get_db)]

class CreateUserRequest(BaseModel):

    email: str

    username: str

    first_name: str

    last_name: str

    password: str

    role: str

class Token(BaseModel):

      access_token: str

      token_type: str

@router.post("/create-user", status_code=status.HTTP_201_CREATED)
async def create_user(db: db_dependency, user_request: CreateUserRequest):

    new_user = Users(
         email = user_request.email,
         username = user_request.username,
         first_name = user_request.first_name,
         last_name = user_request.last_name,
         role = user_request.role,
         hashed_password = bcrypt_context.hash(user_request.password),
    )
    db.add(new_user)
    db.commit()  
    return {"message": "User created successfully"}

form_dependency = Annotated[OAuth2PasswordRequestForm, Depends()]

token_dependency = Annotated[str, Depends(oauth2_bearer)]

# Authenticate user and return user or false if the username and password are correct
def authenticate_user(username: str, password: str, db):
      user = db.query(Users).filter(Users.username == username).first()
      if not user:
            return False
      if not bcrypt_context.verify(password, user.hashed_password):
            return False
      return user

# Authorize user 
# Here we create the token for first time login
def create_access_token(username: str, user_id:int, expires_delta: timedelta):
      encode = {
            "sub": username,
            "id": user_id,
      }
      expired = datetime.now(timezone.utc) + expires_delta
      encode.update({"exp": expired})
      return jwt.encode(encode, SECRET_KEY, algorithm=ALGORITHM)

# Verify & validate token
async def get_current_user(token: token_dependency):
      try:
          payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
          username: str = payload.get("sub")
          user_id: int = payload.get("id")  
          if username is None or user_id is None:
               raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Couldnot validate credentails.')
          return {'username': username, 'id': user_id}
      except JWTError:
           raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Couldnot validate credentails.')

                
          
@router.post("/token", status_code=status.HTTP_200_OK, response_model=Token)
async def login_for_access_token(form_data: form_dependency, db: db_dependency):
      user = authenticate_user(form_data.username, form_data.password, db)
      if not user:
            raise HTTPException(status_code=400, detail="Incorrect username or password")
      token = create_access_token(user.username, user.id, expires_delta=timedelta(minutes=30))
      return {"access_token": token, "token_type": "bearer"}
