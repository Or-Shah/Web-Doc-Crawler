from bs4 import BeautifulSoup, Comment
from crawler.regex.patterns import CSS_COMMENT_REGEX, JS_COMMENT_REGEX

def replacer(match):
    # If it match group1 (a string literal), keep it
    if match.group(1):
        return match.group(1)
    # Otherwise, it's a comment - discard it
    return ""

def remove_css_comments(content: str) -> str:
    """
    Safely strips /* */ comments from CSS.
    Preserves string literals ("...", '...').
    """
    return CSS_COMMENT_REGEX.sub(replacer, content)


def remove_js_comments(content: str) -> str:
    """
    Safely strips // and /* */ comments from JS.
    Preserves string literals ("...", '...', `...`) and regex patterns (/.../).
    """
    return JS_COMMENT_REGEX.sub(replacer, content)


def remove_all_comments(html_content: str) -> str:
    soup = BeautifulSoup(html_content, "html.parser")

    # 1. Strip HTML Comments (<!-- ... -->)
    for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()

    # 2. Strip comments inside inline JS (<script> tags)
    for script in soup.find_all("script"):
        if script.string:
            script.string.replace_with(remove_js_comments(script.string))

    # 3. Strip comments inside inline CSS (<style> tags)
    for style in soup.find_all("style"):
        if style.string:
            style.string.replace_with(remove_css_comments(style.string))

    return str(soup)



# =================================================
# VERIFY URL
# =================================================

def is_url(url: str) -> bool:
    if url is None or not isinstance(url, str):
        return False
    
    if not url.strip():
        return False
    
    if url.startswith("#"):
        return False

    return True