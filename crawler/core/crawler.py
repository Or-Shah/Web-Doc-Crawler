import httpx
import asyncio
import copy

from ..models.url import Url
from ..models.url_store import Visited, FailUrls
from ..models.webpages import FetchedPage, FailedPage

from api.dtos import UserJob

from ..save.saver import save
from ..handlers.retry import handle_error
from ..handlers.security import is_secure

from ..user_url_fiterer import is_allowed_user_url
from ..exceptions import UnallowedUrl

from ..parse.parse_links import parse_links
from ..url.cleaner import clean_urls
from ..url.normalizer import normalize_urls
from ..url.validator.validate import validate_urls

from ..content_to_relative import content_to_relative

# fmt: off

WEB_PAGES = (
    "text/html",
    "text/css",
    # "application/javascript", # not supported till yet!
)

async def process(path: str, content_type: str, url: Url) -> tuple[list[Url], str]:
    with open(path, "r") as file:
        content = file.read()

    parsed_urls = parse_links(content, content_type)    # Parse links from page
    cleaned_urls = clean_urls(parsed_urls)              # Strip whitespaces and remove data:urls.
    norm_urls = normalize_urls(cleaned_urls, url.href)  # Convert relative url to absolute        
    validated_urls = validate_urls(norm_urls, url)      # Validate url syntax
    
    return validated_urls


@is_secure
@handle_error(retries=3)
async def fetch(url: Url, userjob: UserJob, client: httpx.AsyncClient) -> FetchedPage:

    async with client.stream("GET", url.href) as stream:
        stream.raise_for_status()
        
        path = await save(url, userjob, stream) # Save page and return its path
        content_type: str = stream.headers.get("content-type")

        # Parse links from if web page.
        if content_type.startswith(WEB_PAGES):

            # Filter the url base on user defined filters
            if content_type.startswith("text/html") and not is_allowed_user_url(url, userjob):
                raise UnallowedUrl()

            urls = await process(path, content_type, url)
            return FetchedPage(
                path=path,
                url=url,
                urls=urls
            )


                     
async def crawl(userjob: UserJob):
    visited = Visited() # Store unique urls and If url has been fetched return True.
    fetched_pages: list[FetchedPage] = []
    failed_pages: list[FailedPage] = []

    # Create Async client for fetching.
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        urls = [userjob.url]

        # Run until urls
        while urls:

            # Await urls to be fetched
            tasks = [
                fetch(url, userjob, client)
                for url in urls
                if url not in visited
            ]

            # Returned pages
            pages: list[FetchedPage | FailedPage] = await asyncio.gather(*tasks)
            
            # Add fetched pages urls to visited.
            visited.extend(urls)

            
            # Get parsed urls from successfully fetched pages
            # Append pages to its list.
            urls.clear()
            
            for page in pages:
                if isinstance(page, FetchedPage):
                    urls.extend(page.urls)
                    fetched_pages.append(page)

                elif isinstance(page, FailedPage):
                    failed_pages.append(page)


        # ==============================================================================
        # FINALLY CONVERT ALL FETCHED PAGES UrlS TO RELATIVE
        # ==============================================================================
        fail_urls = FailUrls()
        RUN_FILE = False

        for page in failed_pages:
            fail_urls.add(page.url)

        for page in fetched_pages:
            with open(page.path) as file:
                content = file.read()

            rel_content = content_to_relative(content, page, failed_pages, fail_urls)

            with open(page.path, "w") as file:
                file.write(rel_content)


            # Write & Convert urls to Relative of Run File
            # =============================================
            if RUN_FILE is False and page.url.equal(userjob.url):

                run_file = (userjob.url.file or userjob.url.cr_file)
                run_ext = (run_file[run_file.rfind(".") + 1:] or "html")
                run_path = f"downloads/{userjob.id}/RUN.{run_ext}"

                copy_page = copy.deepcopy(page)
                copy_page.url.path = ""
                copy_page.url.host = ""

                run_file_content = content_to_relative(content, copy_page, failed_pages, fail_urls)

                with open(run_path, "w") as file:
                    file.write(run_file_content)

                RUN_FILE = True
