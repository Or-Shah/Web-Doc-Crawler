from ..models.url import Url
from urllib.parse import urljoin

def normalize_urls(urls: list[str], base_url: str):
    norm_urls = []

    for raw, url in urls:

        norm_url = urljoin(base_url, url)

        norm_urls.append((raw, norm_url))

    return norm_urls
    