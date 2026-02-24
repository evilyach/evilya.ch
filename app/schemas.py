from datetime import datetime
from typing import Optional

from pydantic import BaseModel, field_validator


class PostCreate(BaseModel):
    title: str
    slug: str
    content: str
    excerpt: str = ""
    published: bool = False

    @field_validator("slug")
    @classmethod
    def slug_must_be_valid(cls, v: str) -> str:
        import re
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", v):
            raise ValueError("Slug must be lowercase letters, numbers, and hyphens only")
        return v


class PostUpdate(BaseModel):
    title: str
    slug: str
    content: str
    excerpt: str = ""
    published: bool = False

    @field_validator("slug")
    @classmethod
    def slug_must_be_valid(cls, v: str) -> str:
        import re
        if not re.match(r"^[a-z0-9]+(?:-[a-z0-9]+)*$", v):
            raise ValueError("Slug must be lowercase letters, numbers, and hyphens only")
        return v


class PostRead(BaseModel):
    id: int
    title: str
    slug: str
    content: str
    excerpt: Optional[str]
    published: bool
    created_at: datetime
    updated_at: datetime
    views_count: int

    model_config = {"from_attributes": True}
