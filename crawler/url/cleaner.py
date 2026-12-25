from crawler.regex.patterns import DECODE_OR_ENCODE

def quote(hex):
    """Add '%' before each two hex digits"""
    return (
        "%"
        + "%".join((
            hex[x : x+2]
            for x in range(0, len(hex), 2)
        ))
    )

def decode_or_encode_escapes(text) -> str:
    
    def replace_match(match):

        if match.lastgroup == "DECODE":
            return chr(int(match["DECODE"], 16))

        elif match.lastgroup == "ENCODE":
            return quote(match["ENCODE"].encode().hex().upper())
        
    return DECODE_OR_ENCODE.sub(replace_match, text)


def clean(url: str):
    url = url.strip("\"'` \t\r\n")

    url = decode_or_encode_escapes(url)

    if url.lower().startswith((
        "ws://", "wss://", "ftp://", "ftps://", "sftp://", "file://", "data:",
        "blob:", "javascript:", "mailto:", "tel:", "sms:", "irc://", "ssh://",
        "git://", "magnet:", "news:", "nntp://", "about:", "chrome://", "edge://",
        "brave://", "opera://", "vivaldi://", "resource://", "c:"
    )):
        return False

    return url


def clean_urls(urls: set[str]) -> list[tuple[str, str]]:
    """
    Clean urls
    - strips spaces and quotes
    - decode hex escaped characters
    """
    cleaned_urls = []

    for raw_url in urls:
        clean_url = clean(raw_url)
        if clean_url:
            cleaned_urls.append((raw_url, clean_url))

    return cleaned_urls
