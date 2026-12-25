import os
import argparse
import asyncio
import shutil
from uuid import uuid4

from api.dtos import UserJob
from crawler.core.crawler import crawl
from crawler.url.validator.validate import UrlParse
from crawler.models.progress import Progress

Progress.show = True
JOBS: dict[str, UserJob] = {}

parser = argparse.ArgumentParser(
    description="""Recursively crawl a documentation website and save its content for offline reading.
    Configure the starting URL, allowed hosts, and disallowed URLs to control which resources are fetched.
    Displays live crawling progress and formatted events in the terminal."""
)
parser.add_argument(
    "--url",
    type=str,
    help="Starting URL for the crawl. The crawler initially stays within the provided URL's base path."
)

parser.add_argument(
    "--allowed-hosts",
    nargs="*",
    type=str,
    default=set(),
    help="Hosts the crawler is allowed to visit. Defaults to an empty set."
)

parser.add_argument(
    "--unallowed-urls",
    nargs="*",
    type=str,
    default=set(),
    help="Specific URLs to exclude from crawling. Defaults to an empty set."
)
args = parser.parse_args()

# VALIDATING URL
# ===============
if not args.url:
    raise Exception("URL not provided, URL is required.")

if not args.url.startswith("http"):
    raise Exception("Please provide an absolute url example: 'https://example.com'")

cleaned_url = args.url.strip("\"'` \t\r\n")

try:
    url = UrlParse(cleaned_url).validate()
except Exception:
    raise Exception(f"Invalid Url: {args.url!r}, Please provide a valid url.")


job_id = str(uuid4().hex)

userjob = UserJob(
    id=job_id,
    url=url,
    allowed_hosts=args.allowed_hosts,
    unallowed_urls=args.unallowed_urls,
    status='Pending',
    events=['Start'],
)
JOBS[job_id] = userjob

asyncio.run(crawl(userjob=userjob))

folder_path = f"downloads/{job_id}"
zip_base_path = f"downloads/archives/{job_id}"  # shutil adds '.zip' automatically

if os.path.exists(folder_path):
    zip_file_path = shutil.make_archive(zip_base_path, "zip", folder_path)
    print('✅ Done:', zip_file_path)
else:
    print("Something Went Wrong, Downloaded folder does not exists.")

