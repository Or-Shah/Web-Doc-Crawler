import os
import httpx
from .filename_getter import get_filename
from ..events import add_event
from ..models.progress import Progress


"""Download those files which are not parsed"""
async def download_file(url, userjob, path: str, response: httpx.Response):

    total = float(response.headers.get("Content-Length") or 1)

    with open(path, "wb") as file: 

        with Progress(total, url) as progress:

            async for chunk in response.aiter_bytes():
                file.write(chunk)
                progress.update(response.num_bytes_downloaded)

                add_event(
                    userjob=userjob,
                    url=url.href,
                    success=True,
                    total=total,
                    downloaded=response.num_bytes_downloaded
                )



"""Manage the saving"""
async def save(url, userjob, response: httpx.Response) -> str:

    directory = f"downloads/{userjob.id}/{url.directory}"

    if not url.file:
        url.cr_file = get_filename(response)
        file = url.cr_file
    else:
        file = url.file

    file_path = f"{directory}{file}"

    if not os.path.exists(directory):
        os.makedirs(directory)

    await download_file(url, userjob, file_path, response)

    return file_path
        
