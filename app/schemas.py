from typing import Annotated, Optional
from pydantic import BaseModel, EmailStr, Field, StringConstraints, ConfigDict

# NameStr = Annotated[str, StringConstraints(min_length=1, max_length=100)]
# year_started

class AuthorCreate(BaseModel):
    name: Annotated[str, StringConstraints(min_length=1, max_length=100)]
    email: EmailStr
    year_started: Annotated[int, Ge(1900), Le(2100)]

class AuthorRead(AuthorCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int

class BookCreate(BaseModel):
    title: Annotated[str, StringConstraints(min_length=1, max_length=255)]
    pages: Annotated[int, Ge(1), Le(10000)]
    author_id: int

class BookRead(BookCreate):
    model_config =ConfigDict(from_attributes=True)
    id: int

