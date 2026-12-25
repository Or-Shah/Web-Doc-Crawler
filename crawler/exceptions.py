class UnallowedUrl(Exception):
    pass

class UrlError(Exception):
    def __str__(self):
        return " - ".join(self.args)