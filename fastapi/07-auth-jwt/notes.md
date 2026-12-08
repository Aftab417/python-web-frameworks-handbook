# 07 — Authentication with OAuth2 & JWT

## Why this matters

Most APIs need to know *who* is calling. The standard pattern for token-based auth in FastAPI is the **OAuth2 password flow with JWT bearer tokens**:

1. Client POSTs username + password to `/token` (a form, per the OAuth2 spec).
2. Server verifies credentials, returns a signed **JWT** access token.
3. Client sends `Authorization: Bearer <token>` on every subsequent request.
4. A `get_current_user` dependency decodes the token and injects the user.

```bash
pip install pyjwt "passlib[bcrypt]"
```

(`pyjwt` for tokens; `passlib` + `bcrypt` for password hashing.)

## Password hashing (never store plaintext!)

```python
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(plain: str) -> str:
    return pwd_context.hash(plain)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)
```

bcrypt is deliberately slow and salted — the same password hashes differently every time, and brute-forcing is expensive. **Never** compare passwords with `==`, never log them, never store them un-hashed.

> Note: `passlib` + `bcrypt>=4.1` prints a harmless version-detection warning; pinning `bcrypt<4.1` or using the `bcrypt` library directly are common workarounds.

## What is a JWT?

A JSON Web Token is three base64url parts: `header.payload.signature`.

- The **payload** (claims) typically holds `sub` (subject — the username/user id) and `exp` (expiry).
- The **signature** is an HMAC (e.g. HS256) over header+payload using a server-side secret. Anyone can *read* a JWT (it is not encrypted!) but nobody can *forge or alter* one without the secret.

```python
from datetime import datetime, timedelta, timezone
import jwt   # from the pyjwt package

SECRET_KEY = "change-me"        # generate with: openssl rand -hex 32
ALGORITHM = "HS256"

def create_access_token(subject: str, expires_minutes: int = 30) -> str:
    payload = {
        "sub": subject,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    # raises jwt.ExpiredSignatureError / jwt.InvalidTokenError on bad tokens
```

`jwt.decode` verifies the signature **and** the `exp` claim automatically.

## `OAuth2PasswordBearer` and the token endpoint

```python
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

@app.post("/token")
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()]):
    user = authenticate(form.username, form.password)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return {"access_token": create_access_token(user.username), "token_type": "bearer"}
```

- `OAuth2PasswordBearer(tokenUrl="token")` is itself a **dependency**: it extracts the token from the `Authorization: Bearer ...` header (401 if missing) and tells `/docs` where to log in — the green **Authorize** button.
- `OAuth2PasswordRequestForm` gives you the spec-compliant *form* fields (`username`, `password`) — this endpoint takes form data, not JSON.
- The response **must** be `{"access_token": ..., "token_type": "bearer"}` for Swagger UI's Authorize flow to work.

## The `get_current_user` dependency

```python
def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> User:
    credentials_error = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token(token)
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_error
    except jwt.InvalidTokenError:
        raise credentials_error
    user = get_user_from_db(username)
    if user is None:
        raise credentials_error
    return user

CurrentUser = Annotated[User, Depends(get_current_user)]
```

Protecting a route is now one parameter:

```python
@app.get("/users/me")
def me(user: CurrentUser):
    return user
```

Everything from module 05 applies: it's cached per request, testable via `dependency_overrides`, and attachable at router level to protect whole route groups.

## Trying it in /docs

1. Click **Authorize**, enter username/password — Swagger calls `/token` and stores the JWT.
2. Every "Try it out" request now sends the `Authorization` header automatically.

## ⚠️ Gotchas

- **JWTs are readable by anyone.** Never put secrets (passwords, card numbers) in the payload — only identifiers and claims.
- **Hardcoded `SECRET_KEY` is for demos only.** In production, load it from the environment (module 10); anyone with the key can mint valid tokens.
- **`sub` must be a string** per the JWT spec — stringify numeric user IDs (`str(user.id)`).
- **Use timezone-aware datetimes** (`datetime.now(timezone.utc)`) for `exp`; naive datetimes cause subtle off-by-timezone expiry bugs.
- **Stateless means non-revocable.** A JWT is valid until it expires — you can't "log out" server-side without extra machinery (short expiries + refresh tokens, or a token blocklist).
- **Return the same 401 for "no such user" and "wrong password"** — don't leak which usernames exist.
- **The login endpoint is form-encoded.** Sending JSON to `/token` yields a confusing 422.

## Best practices

- Keep all auth code in one module (`auth.py`) exporting `CurrentUser` — the rest of the app just imports the alias.
- Short access-token lifetimes (15–60 min).
- Always include `headers={"WWW-Authenticate": "Bearer"}` on 401s (spec compliance).

## Try it

Run `auth_app.py`, register via `POST /register`, click Authorize with those credentials, and call `GET /users/me`. Then: add an `is_admin` flag to the fake user store and write a `get_current_admin` dependency (that *depends on* `get_current_user`) returning 403 for non-admins; protect a new `/admin/stats` route with it.
