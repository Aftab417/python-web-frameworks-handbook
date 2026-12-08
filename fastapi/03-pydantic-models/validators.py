# Demonstrates: field_validator (transform + reject), model_validator (cross-field),
# and how FastAPI surfaces validator errors as 422 responses.
# Run: uvicorn validators:app --reload  ->  POST /signup in /docs
# (Also runnable standalone: python validators.py)

from fastapi import FastAPI
from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

app = FastAPI(title="Pydantic Validators")


class Signup(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=8)
    password_confirm: str

    @field_validator("username")
    @classmethod
    def username_alphanumeric(cls, v: str) -> str:
        if not v.isalnum():
            raise ValueError("username must be alphanumeric")
        return v.lower()  # validators can transform the value

    @model_validator(mode="after")
    def passwords_match(self) -> "Signup":
        if self.password != self.password_confirm:
            raise ValueError("passwords do not match")
        return self


@app.post("/signup")
def signup(data: Signup):
    # A failing validator never reaches here — FastAPI returns 422 automatically.
    return {"created": data.username}


if __name__ == "__main__":
    print(Signup(username="Ada99", password="secret123", password_confirm="secret123"))
    try:
        Signup(username="Ada99", password="secret123", password_confirm="different")
    except ValidationError as e:
        print(e)
