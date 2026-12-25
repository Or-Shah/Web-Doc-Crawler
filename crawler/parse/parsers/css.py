from .utils import remove_css_comments, is_url
from crawler.regex.patterns import CSS_URL_REGEX

def parse_css(*, content: str | None = None, clean_content: str | None = None) -> set:
    if clean_content is None:
        clean_content = remove_css_comments(content)

    urls = set()

    for match in CSS_URL_REGEX.finditer(clean_content):
        url = (
            match["URL1"]
            or match["URL2"]
            or match["URL3"]
            or match["URL4"]
            or match["URL5"]
            or match["URL6"]
        )

        if is_url(url):
            urls.add(url)
            
    return urls