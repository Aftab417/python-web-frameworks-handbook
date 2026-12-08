# 03 — Pydantic Models (v2)

## Why this matters

Pydantic is the data backbone of FastAPI. Every request body, response model, and settings object is a Pydantic model. Understanding Pydantic v2 well pays off in *every* later module.

A Pydantic model is a class that **parses and validates data at runtime** using type hints — the same hints your editor and type checker already understand.

## BaseModel basics

```python
from pydantic import BaseModel

class User(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool = True          # default -> optional field
    nickname: str | None = None     # optional and nullable
```

```python
u = User(id="1", name="Ada", email="ada@example.com")
u.id          # 1  (the "1" string was coerced to int)
User(id="x", name="Ada", email="a@b.c")   # raises pydantic.ValidationError
```

Pydantic v2 coerces "close enough" input by default (`"1"` → `1`) — this is *lax* mode. Strict mode is available per-field (`Field(strict=True)`) or per-model.

Useful field types beyond builtins: `datetime`, `date`, `UUID`, `Decimal`, `EmailStr` (needs `pip install "pydantic[email]"`), `HttpUrl`, `SecretStr`.

## `Field()` — constraints and metadata

```python
from pydantic import BaseModel, Field

class Product(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price: float = Field(gt=0, description="Price in USD")
    tags: list[str] = Field(default_factory=list)   # NEVER `= []` mutable default
    sku: str = Field(pattern=r"^[A-Z]{3}-\d{4}$")
```

`Field()` is to model fields what `Query()`/`Path()` is to parameters: constraints (`gt`, `ge`, `lt`, `le`, `min_length`, `max_length`, `pattern`), defaults (`default`, `default_factory`), and docs metadata (`title`, `description`, `examples`).

## Custom validators

### `field_validator` — one field at a time

```python
from pydantic import BaseModel, field_validator

class Signup(BaseModel):
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.isalnum():
            raise ValueError("must be alphanumeric")
        return v.lower()            # validators can also transform
```

- Decorate with `@field_validator("field_name")`; it's a **classmethod** (v is the value).
- Raise `ValueError` to reject; **return** the (possibly transformed) value to accept.
- `mode="before"` runs the validator on the raw input *before* type coercion.

### `model_validator` — cross-field validation

```python
from pydantic import model_validator

class Signup(BaseModel):
    password: str
    password_confirm: str

    @model_validator(mode="after")
    def passwords_match(self) -> "Signup":
        if self.password != self.password_confirm:
            raise ValueError("passwords do not match")
        return self
```

`mode="after"` receives the fully-built model instance (`self`) — the usual choice. `mode="before"` receives the raw input dict.

## Nested models

Models compose naturally; validation recurses:

```python
class Address(BaseModel):
    city: str
    zip_code: str

class Customer(BaseModel):
    name: str
    address: Address
    past_addresses: list[Address] = []
```

FastAPI generates nested JSON Schema for the docs automatically.

## Serialization: `model_dump` and friends

Pydantic v2 renamed the v1 methods:

| v1 (old) | v2 (current) |
|---|---|
| `.dict()` | `.model_dump()` |
| `.json()` | `.model_dump_json()` |
| `.parse_obj(x)` | `.model_validate(x)` |
| `.parse_raw(s)` | `.model_validate_json(s)` |
| `class Config:` | `model_config = ConfigDict(...)` |

Handy `model_dump` options:

```python
u.model_dump(exclude={"password"})     # drop fields
u.model_dump(include={"id", "name"})   # keep only these
u.model_dump(exclude_unset=True)       # only fields the caller actually sent (PATCH!)
u.model_dump(exclude_none=True)        # drop fields that are None
u.model_dump(mode="json")              # JSON-safe types (datetime -> str, etc.)
```

## Model configuration

```python
from pydantic import BaseModel, ConfigDict

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # read from ORM objects (module 06)
    id: int
    name: str
```

Other useful config: `str_strip_whitespace=True`, `extra="forbid"` (reject unknown fields), `frozen=True` (immutable).

## ⚠️ Gotchas

- **v1 vs v2 API.** Tons of old tutorials use `.dict()`, `@validator`, `class Config`, `orm_mode = True`. In v2 these are `.model_dump()`, `@field_validator`, `model_config = ConfigDict(...)`, `from_attributes=True`. Deprecation warnings today, errors tomorrow.
- **Mutable defaults:** use `Field(default_factory=list)`, not `= []` — Pydantic actually protects you here (it deep-copies defaults), but `default_factory` is the idiomatic, type-checker-friendly form.
- **`Optional[str]` ≠ "optional field".** `nickname: str | None` with **no default** is still *required* (you must pass it, even if `None`). Add `= None` to make it truly optional.
- **Validators must return the value.** Forgetting `return v` silently sets the field to `None`.
- **Coercion surprises:** lax mode turns `1` into `True` for a `bool` field and `"1"` into `1` for `int`. Use `strict=True` where that matters.

## Best practices

- Define separate models per purpose: `UserCreate` (input), `UserOut` (output, no password), `UserUpdate` (all-optional for PATCH). Don't reuse one model for everything.
- Put constraints in `Field()` rather than in validators when a built-in constraint exists.
- Use `model_dump(exclude_unset=True)` to implement partial updates correctly.

## Try it

Model a `BlogPost` with `title` (5–120 chars), `slug` (lowercase-dashes pattern), `tags` (list of str, default empty), `published_at` (`datetime | None = None`), and a `field_validator` that title-cases the title. Add a `model_validator` requiring that a post with `published_at` set must have at least one tag. Instantiate valid and invalid examples in a plain script and print `model_dump_json(indent=2)`.
