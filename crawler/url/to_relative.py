from ..models.url import Url

# ==============================================================================
# UTILS
# ==============================================================================
# fmt: off
def dots(n : int) -> str:
    return '../' * n


# Format: Path
def formated(dots: str, path: str, url: Url) -> str:
    dots = dots.removesuffix("/")

    if not path.endswith("/"):
        path += "/"
    if not path.startswith("/"):
        path = "/" + path

    return (
        dots 
        + path
        + (url.file or url.cr_file)
        + url.fragment
    )

# ==============================================================================
# CONVERT URLS TO RELATIVE PATHS
# ==============================================================================


def url_to_relative(url: Url, page: Url) -> str:

    # Check: Current directory
    if url.path == page.path:
        return formated('./', '', url)

    # Split: Directory into elements and directory include (host + path)
    url_paths = [
        path
        for path in url.directory.split("/")
        if path
    ]

    page_paths = [
        path
        for path in page.directory.split("/")
        if path
    ]
    
    # Get: Len and max len
    len_url = len(url_paths)
    len_page = len(page_paths)

    max_len = max(len_url, len_page)

    # Extend: Short lists to max lenght
    extnd_url_paths = url_paths + [''] * (max_len - len_url)
    extnd_page_paths = page_paths + [''] * (max_len - len_page)

    # Find: Path type and make path
    for u,p, index in zip(extnd_url_paths, extnd_page_paths, range(max_len)):
        # Listen for change
        if u != p:

            # Type: Change directory
            if p and u:
                path = '/'.join(url_paths[index:])
                return formated(
                    dots(len_page - index),
                    path,
                    url
                )
            
            # Type: Child directory
            elif p == "": 
                path = '/'.join(url_paths[index:])
                return formated(
                    './',
                    path,
                    url
                )
            
            # Type: parent directory
            elif u == "":
                return formated(
                    dots(len_page - index),
                    '',
                    url
                )