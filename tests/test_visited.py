from crawler.models.url_store import Visited
from crawler.models.url import Url


urls = [
    # First occurrence: new URL
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/",
                "QUERY": ["key=value", "key=value2"]
            },
            raw="https://domain.com/?key=value&key=value2",
            base="https://domain.com/?key=value&key=value2"
        ),
        False
    ),

    # Same URL with query parameters in a different order
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/",
                "QUERY": ["key=value2", "key=value"]
            },
            raw="https://domain.com/?keyvalue2&key=value",
            base="https://domain.com/?key=value2&key=value"
        ),
        True
    ),

    # Same URL with a fragment
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/",
                "QUERY": ["key=value", "key=value2"],
                "FRAGMENT": "section"
            },
            raw="https://domain.com/?key=value&key=value2#section",
            base="https://domain.com/?key=value&key=value2#section"
        ),
        True
    ),

    # Same URL with a different fragment
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/",
                "QUERY": ["key=value", "key=value2"],
                "FRAGMENT": "another-section"
            },
            raw="https://domain.com/?key=value&key=value2#another-section",
            base="https://domain.com/?key=value&key=value2#another-section"
        ),
        True
    ),

    # Different query value: new URL
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/",
                "QUERY": ["key=value", "key=value3"]
            },
            raw="https://domain.com/?key=value&key=value3",
            base="https://domain.com/?key=value&key=value3"
        ),
        False
    ),

    # Same query with a different parameter order
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/",
                "QUERY": ["key=value3", "key=value"]
            },
            raw="https://domain.com/?key=value3&key=value",
            base="https://domain.com/?key=value3&key=value"
        ),
        True
    ),

    # Different host: new URL
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "example.com",
                "PATH": "/"
            },
            raw="https://example.com/",
            base="https://example.com/"
        ),
        False
    ),

    # Different scheme: new URL
    (
        Url(
            data={
                "SCHEME": "http",
                "HOST": "domain.com",
                "PATH": "/"
            },
            raw="http://domain.com/",
            base="http://domain.com/"
        ),
        False
    ),

    # Different path: new URL
    (
        Url(
            data={
                "SCHEME": "https",
                "HOST": "domain.com",
                "PATH": "/docs/"
            },
            raw="https://domain.com/docs/",
            base="https://domain.com/docs/"
        ),
        False
    ),
]


def test_visited_urls():
    visited = Visited()
    test_box = set()

    for url, present in urls:
        if present:
            assert url in visited
        else:
            assert url not in visited
            visited.add(url)
            test_box.add(url)

        assert test_box == set(visited.unique_urls)
        