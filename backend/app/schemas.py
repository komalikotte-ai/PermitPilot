from pydantic import BaseModel, Field, field_validator
from typing import Optional

class RecordCreate(BaseModel):
    entity_type: str = Field(min_length=2, max_length=40)
    code: str = Field(min_length=2, max_length=40)
    name: str = Field(min_length=2, max_length=180)
    category: str = "General"
    owner: str = "Unassigned"
    status: str = "Open"
    priority: str = "Normal"
    description: str = ""
    due_date: Optional[str] = None

class RecordUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=180)
    category: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None

class Transition(BaseModel):
    status: str
    actor: str = "Demo Operator"
    note: str = ""


class CommentCreate(BaseModel):
    author: str = "Demo Operator"
    body: str = Field(min_length=1, max_length=4000)

    @field_validator("body")
    @classmethod
    def body_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Comment body must contain non-whitespace characters")
        return value

class SavedFilterCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    entity_type: Optional[str] = None
    status: Optional[str] = None
    query: Optional[str] = None

class BulkStatus(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    status: str
    actor: str = "Demo Operator"
    note: str = "Bulk update"
