from .parsers.css import parse_css
from .parsers.html import parse_html
from .parsers.js import parse_js


def parse_links(content: str, content_type: str) -> list:
    if content_type.startswith("text/html"):
        return parse_html(content=content)
    elif content_type.startswith("text/css"):
        return parse_css(content=content)
    elif content_type.startswith("application/javascript"):
        return parse_js(content=content)

