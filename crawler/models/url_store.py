class UrlStorer:
    def __init__(self):
        self.unique_urls = []
    
    def add(self, url):
        if url not in self:
            self.unique_urls.append(url)

    def extend(self, urls):
        for url in urls:
            if url not in self:
                self.unique_urls.append(url)

    def __contains__(self, url) -> bool:
        for x in self.unique_urls:
            if url.equal(x):
                return True
        return False

    def __str__(self):
        return f"{{ {', '.join(str(url) for url in self._urls)} }}"


class Visited(UrlStorer):
    pass

class FailUrls(UrlStorer):
    pass


