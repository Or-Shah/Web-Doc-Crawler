from dataclasses import dataclass
from .url import Url

@dataclass
class FetchedPage:
    path: str
    url: Url
    urls: list[Url]


@dataclass
class FailedPage:
    url: Url
    status_code: int


