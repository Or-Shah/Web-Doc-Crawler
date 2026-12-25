from dataclasses import dataclass
from crawler.models.url import Url
from pydantic import HttpUrl

@dataclass
class UserJob:
    id: str
    url: Url
    allowed_hosts: set[str]
    unallowed_urls: set[HttpUrl]
    status: str
    events: list

