from typing import Annotated
from pydantic import BaseModel, HttpUrl, Field

class UserFilters(BaseModel):
    allowed_hosts: Annotated[set[str], Field(
        examples=[
            ["example.com"]
        ]
    )] = set()
    unallowed_urls: Annotated[set[HttpUrl], Field(examples=[
        ["https://example.com"]
    ])] = set()



class Event(BaseModel):
    url: str
    success: bool = False
    retry: int = 0
    total: float = 0
    downloaded: float = 0
    percent_downloaded: float = 0
    message: str | None = None
