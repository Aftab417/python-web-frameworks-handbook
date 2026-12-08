# Demonstrates: OAuth2 password flow end-to-end — password hashing (passlib/bcrypt),
# JWT create/decode (pyjwt), OAuth2PasswordBearer, get_current_user, protected routes.
# Uses an in-memory user store so the focus stays on auth (DB version: see project/).
# Requires: pip install pyjwt "passlib[bcrypt]"
# Run: uvicorn auth_app:app --reload  ->  http://127.0.0.1:8000/docs
#   1. POST /register to create a user
#   2. Click "Authorize", log in
#   3. Call GET /users/me

from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from passlib.context import CryptContext
from pydantic import BaseModel, Field

# --- config (demo values — load from environment in real apps, see module 10) --

SECRET_KEY = "demo-secret-do-not-use-in-production"  # openssl rand -hex 32
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

app = FastAPI(title="JWT Auth")

# --- fake user "database" -----------------------------------------------------

fake_users: dict[str, dict] = {}  # username -> {"username": ..., "hashed_password": ...}

# --- schemas ------------------------------------------------------------------


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8)


class UserOut(BaseModel):
    username: str


class Token(BaseModel):
    access_token: str
    token_type: str


# --- helpers ------------------------------------------------------------------


def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(subject: str) -> str:
    payload = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> dict:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_error
    except jwt.InvalidTokenError:  # covers expired and malformed tokens
        raise credentials_error
    user = fake_users.get(username)
    if user is None:
        raise credentials_error
    return user


CurrentUser = Annotated[dict, Depends(get_current_user)]

# --- endpoints ----------------------------------------------------------------


@app.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate):
    if data.username in fake_users:
        raise HTTPException(status_code=409, detail="Username already taken")
    fake_users[data.username] = {
        "username": data.username,
        "hashed_password": hash_password(data.password),
    }
    return {"username": data.username}


@app.post("/token", response_model=Token)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = fake_users.get(form.username)
    # Same error whether the user is missing or the password is wrong.
    if user is None or not verify_password(form.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token(user["username"]), "token_type": "bearer"}


@app.get("/users/me", response_model=UserOut)
def me(user: CurrentUser):
    return {"username": user["username"]}


@app.get("/public")
def public():
    return {"message": "No token needed here"}
