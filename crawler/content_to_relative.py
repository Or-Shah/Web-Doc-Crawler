import re
from .models.webpages import FetchedPage, FailedPage
from .models.url import Url
from .url.to_relative import url_to_relative

STATUS = {
  0: {
    "message": "Unable to Fetch Page",
    "description": "An unexpected system or network error occurred while trying to fetch this page."
  },
  1: {
    "message": "Page Filtered",
    "description": "This page was not fetched because it matched a your-defined filter."
  },
  400: {
    "message": "Page Rejected",
    "description": "The destination server rejected the request, so the page could not be fetched."
  },
  404: {
    "message": "Page Not Found",
    "description": "The destination server could not find the requested page."
  },
  429: {
    "message": "Too Many Requests",
    "description": "The destination server temporarily limited the request."
  },
  500: {
    "message": "Page Unavailable",
    "description": "The page could not be fetched after the maximum number of retry attempts."
  }
}

def replace(old, new, content): 
    return re.sub(
        fr"(\"|'){old}\1",
        f'"{new}"',
        content
    )

# ==============================================================================
# UTILS
# ==============================================================================

def content_to_relative(
        content: str, page: FetchedPage, failed_pages: list[FailedPage], fail_urls: list[Url]
    ):
    """Convert content fetched urls to relative"""
    for url in page.urls:
        if url not in fail_urls:
            content = replace(url.raw, url_to_relative(url, page.url), content)

    # Return the failed pages with custom message pages
    for fail_page in failed_pages:
        status = STATUS.get(fail_page.status_code, STATUS.get(0))
        message = status.get("message")
        rep = f"{message}: {fail_page.url.raw}"
        content = replace(fail_page.url.raw, rep, content)
    return content



