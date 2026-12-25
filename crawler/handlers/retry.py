import httpx
from ..models.webpages import FailedPage
from ..models.url import Url
from ..exceptions import UnallowedUrl
from traceback import print_exc
from ..events import add_event

RETRYABLE = {
    408,
    425,
    429,
    500,
    502,
    503,
    504,
}


class FetchStatus:
    SYSTEM_ERROR = 0
    FILTERED = 1
    REJECTED = 400
    NOT_FOUND = 404
    FETCH_FAILED = 500
    REDIRECTION = 301


def classify_http_error(exc: httpx.HTTPStatusError):
        status_code = exc.response.status_code

        if status_code == 404:
            return FetchStatus.NOT_FOUND
        
        elif status_code == 301:
            return FetchStatus.REDIRECTION
        
        elif status_code in RETRYABLE:
            return FetchStatus.FETCH_FAILED
        
        return FetchStatus.REJECTED


def handle_error(retries=3):
    def decor(func):
        async def wrapper(url: Url, userjob, client):
            args = {"url": url.href, "userjob": userjob} # is add_event arguments

            for retry in range(1, retries + 1):
                try:
                    return await func(url, userjob, client)

                except (httpx.NetworkError, httpx.TimeoutException) as e:
                    add_event(
                        **args,
                        retry=retries - retry,
                        message="Network Error",
                    )
                    if retries - retry == 0:
                        return FailedPage(
                            url=url,
                            status_code=FetchStatus.FETCH_FAILED,
                        )

                except httpx.HTTPStatusError as e:
                    
                    status = classify_http_error(e)

                    if status == FetchStatus.REDIRECTION:
                        add_event(
                            **args,                           
                            retry=retries - retry,
                            message="Redirection Error",
                        )
                        if retries - retry == 0:
                            return FailedPage(
                                url=url,
                                status_code=status
                            )
                        path = e.response.headers.get("location")
                        url.path = path
                        continue


                    if status == FetchStatus.FETCH_FAILED:
                        add_event(
                            **args,                
                            retry=retries - retry,
                            message="Page Unavailable"
                        )

                        if retry == retries - 1:
                            return FailedPage(
                                url=url,
                                status_code=status
                            )

                    else:
                        add_event(
                            **args,
                            retry=0,
                            message="Unable to Fetch Page"
                        )
                        return FailedPage(
                            url=url,
                            status_code=status
                        )
                    
                except UnallowedUrl as e:
                    add_event(
                        **args,
                        retry=0,
                        message="Page Filtered"
                    )
                    return FailedPage(
                        url=url,
                        status_code=FetchStatus.FILTERED
                    )
                except Exception as e:
                    add_event(
                        **args,
                        retry=0,
                        message="Something Went Wrong!"
                    )
                    print_exc()
                    return FailedPage(
                        url=url,
                        status_code=FetchStatus.SYSTEM_ERROR
                    )


        return wrapper
    return decor
