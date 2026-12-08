# Demonstrates: BaseModel, Field() constraints, nested models, model_dump options.
# Run as a plain script (no server needed): python models_basics.py

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Address(BaseModel):
    city: str
    zip_code: str = Field(pattern=r"^\d{5}$")


class Customer(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int
    name: str = Field(min_length=1, max_length=100)
    email: str
    signup_at: datetime
    address: Address
    tags: list[str] = Field(default_factory=list)
    nickname: str | None = None


if __name__ == "__main__":
    # Valid input — note coercion: "7" -> 7, ISO string -> datetime
    c = Customer(
        id="7",
        name="  Ada Lovelace  ",
        email="ada@example.com",
        signup_at="2026-01-15T10:30:00",
        address={"city": "London", "zip_code": "12345"},
    )
    print("name (stripped):", repr(c.name))
    print("full dump:", c.model_dump())
    print("json-safe dump:", c.model_dump(mode="json"))
    print("partial dump:", c.model_dump(include={"id", "name"}))
    print("exclude_unset:", c.model_dump(exclude_unset=True))

    # Invalid input — nested error path points at address.zip_code
    try:
        Customer(
            id=8,
            name="Grace",
            email="g@example.com",
            signup_at="2026-01-15T10:30:00",
            address={"city": "NYC", "zip_code": "abc"},
        )
    except ValidationError as e:
        print("\nValidation failed:")
        print(e)
