from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import date
from .domain import ENTITY_TYPES, STATUSES

PRIORITIES = {"Low", "Normal", "High", "Critical"}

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

    @field_validator("code")
    @classmethod
    def normalize_code(cls, value: str) -> str:
        normalized = value.strip().upper()
        if len(normalized) < 2:
            raise ValueError("code must contain at least 2 non-whitespace characters")
        return normalized

    @field_validator("name")
    @classmethod
    def normalize_name(cls, value: str) -> str:
        normalized = value.strip()
        if len(normalized) < 2:
            raise ValueError("name must contain at least 2 non-whitespace characters")
        return normalized

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            try:
                date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError("due_date must use YYYY-MM-DD format") from exc
        return value

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, value: str) -> str:
        if value not in PRIORITIES:
            raise ValueError(f"priority must be one of: {', '.join(sorted(PRIORITIES))}")
        return value

class RecordUpdate(BaseModel):(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=180)
    category: Optional[str] = None
    owner: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None

    @field_validator("due_date")
    @classmethod
    def validate_due_date(cls, value: Optional[str]) -> Optional[str]:
        if value is not None:
            try:
                date.fromisoformat(value)
            except ValueError as exc:
                raise ValueError("due_date must use YYYY-MM-DD format") from exc
        return value

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in PRIORITIES:
            raise ValueError(f"priority must be one of: {', '.join(sorted(PRIORITIES))}")
        return value

class Transition(BaseModel):(BaseModel):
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

    @field_validator("entity_type")
    @classmethod
    def validate_entity_type(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in ENTITY_TYPES:
            raise ValueError(f"Unsupported entity type: {value}")
        return value

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in STATUSES:
            raise ValueError(f"Unknown status: {value}")
        return value

class BulkStatus(BaseModel):
    record_ids: list[int] = Field(min_length=1, max_length=100)
    status: str
    actor: str = "Demo Operator"
    note: str = "Bulk update"
