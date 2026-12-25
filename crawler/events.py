from api.schemas import Event


def add_event(
    userjob,
    url: str,
    success: bool = False,
    retry: int = 0,
    total: int = 0,
    downloaded: int = 0,
    message: str | None = None,
):
    if total <= 0:
        total = 1
        
    event = Event(
        url=url,
        success=success,
        retry=retry,
        total=total,
        downloaded=downloaded,
        percent_downloaded=(downloaded * 100) / total,
        message=message
    )
    userjob.events.append(event)
    

