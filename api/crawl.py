import os
import uuid
import shutil
import asyncio
from collections.abc import AsyncIterator
from typing import Annotated
from traceback import print_exc

from fastapi import APIRouter, HTTPException, BackgroundTasks, status, Query
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.sse import EventSourceResponse

from .schemas import UserFilters, Event
from .dtos import UserJob
from crawler.core.crawler import crawl
from crawler.url.validator.validate import UrlParse


router = APIRouter()

JOBS = {}

async def crawl_handler(userjob):
    """
    Handles crawl job completion and errors.
    """
    try:
        result = await crawl(userjob)
        userjob.status = 'Done'
        userjob.events.append('Done')
        return result
    
    except Exception as e:
        userjob.status = "Error"
        print(e)
        print_exc()



@router.post("/crawl/job")
async def create_job(

    url: Annotated[str, Query(
        examples=["https://www.python-httpx.org/"],
        example="https://www.python-httpx.org/"
    )],

    user_filters: UserFilters,
    background_task: BackgroundTasks

    ) -> dict[str, str]:
    """
    Creates and starts a crawl job using the provided request data.
    Returns a job ID that you can use to connect to the events endpoint (`/crawl/{job_id}/events`)
    and receive live crawling progress and status updates through Server-Sent Events (SSE).
    """

    try:
        url = UrlParse(url).validate()
    except Exception as e:
        print(e)
        raise HTTPException(
            status_code=status.HTTP_406_NOT_ACCEPTABLE, 
            detail="Please provide a valid url"
        )

    
    job_id = str(uuid.uuid4())

    userjob = UserJob(
        id=job_id,
        url=url,
        allowed_hosts=user_filters.allowed_hosts,
        unallowed_urls=user_filters.unallowed_urls,
        status='Pending',
        events=['Start'],
    )
    JOBS[job_id] = userjob

    background_task.add_task(crawl_handler, userjob)

    return {"job_id": job_id, "path": f"/crawl/{job_id}/events"}


@router.get("/crawl/{job_id}/events", response_class=EventSourceResponse)
async def crawl_events(job_id: str) -> AsyncIterator[Event | str]:
    """
    Streams live crawling events for the specified job using Server-Sent Events (SSE).
    Provides real-time updates on crawling progress, including fetched URLs,
    completion percentage, and job status. `Note that FastAPI's built-in API documentation
    does not support testing streaming responses`. Use an SSE-compatible client or open the
    endpoint URL directly in a browser to receive events.
    """
    job = JOBS.get(job_id)

    if not job:
        yield "Job not found"
        return

    if job.status == "Error":
        yield "Job has failed"
        return

    i = 0
    while True:
        if job.status == 'Error':
            yield "Error"
            break

        if job.events[i] == 'Done':
            yield job.events[i]
            break

        if job.events[i] == job.events[-1]:
            await asyncio.sleep(0.3)
            continue

        yield job.events[i]
        i += 1



@router.get("/crawl/{job_id}/zip")
async def download_zip(job_id: str) -> FileResponse:
    """
    Creates a ZIP archive containing the fetched files and folders 
    from the specified crawl joband returns the archive as a downloadable ZIP file.
    """
    folder_path = f"downloads/{job_id}"
    zip_base_path = f"downloads/archives/{job_id}"  # shutil adds '.zip' automatically

    job = JOBS.get(job_id)

    if not job and not os.path.exists(folder_path):
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job:
        if job.status == "Error":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Job failed to complete")

        if job.status == "Pending":
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Job is in pending, Please wait till finish")

    if not os.path.exists(f"downloads/{job_id}"):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job file is missing")

    # 1. Create the zip file (creates 'downloads/{job_id}.zip')
    zip_file_path = shutil.make_archive(zip_base_path, "zip", folder_path)
    
    # 2. Stream the actual file back to the user
    return FileResponse(
        path=zip_file_path,
        media_type="application/zip",
        filename=f"crawl_{job_id}.zip"
    )


@router.get("/")
def welcome() -> HTMLResponse:
    with open("frontend.html") as file:
        frontend = file.read()
    return HTMLResponse(
        content=frontend,
        media_type="text/html"
    )
    