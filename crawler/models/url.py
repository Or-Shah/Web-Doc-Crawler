class Url:

    def __init__(self, data, raw, base):
        self.scheme = data.get("SCHEME")
        self.host = data.get("HOST")
        self.port = data.get("PORT", "")
        self.path = data.get("PATH", "/")

        if not self.path.endswith("/"):
            self.path += "/"

        self.file = data.get("FILE", "")

        if not self.file:
            self.file = "index.html"

        self.query = data.get("QUERY", "")
        self.fragment = data.get("FRAGMENT", "")
        self.raw = raw
        self.base = base
        self.cr_file = ''


    @property
    def directory(self):
        """Decode the percent encoded host + path and return as string"""
        source = list(self.host + self.path)
        pos = 0
        while pos < len(source):
            if source[pos] == "%":
                hex = source[pos+1] + source[pos+2]
                try:
                    char = chr(int(hex, 16))
                    source[pos : pos+3] = list(char)
                except Exception:
                    source.insert(pos + 1, "25")
            pos += 1
        
        return "".join(source)

    @property
    def file_path(self):
        return self.host + self.path + self.file

    @property
    def href(self):
        return (
            self.scheme 
            + "://"
            + self.host
            + (":" if self.port else "")
            + self.port
            + self.path
            + self.file
            + ("?" if self.query else "")
            + "&".join(self.query)
            + self.fragment
        )

    def __str__(self):
        return self.href

    def __repr__(self):
        return self.href
    
        SPACES = 10
        return "\n".join(
            [
                f"- {attribute.ljust(SPACES)}: "
                + f"{getattr(self, attribute)}"
                for attribute in (
                    "scheme", "host", "port",
                    "path", "file", "cr_file", "query",
                    "fragment", "raw", "href", "base"
                )
            ]
        ) + "\n"

    def equal(self, other: Url, *, strict: bool = False):
        """
        Compare all its components with other components excluding fragment
        and query is compared as a set.
        """
        for item in ("scheme", "host", "port", "path", "file"):
            if getattr(self, item) != getattr(other, item):
                return False

        if set(self.query) != set(other.query):
            return False

        if strict is True and self.fragment != other.fragment:
            return False

        return True

    def greater_ornot_equal(self, other: Url):
        """
        Run this function only on the base user url object in filters
        because it can behave unexpected for other url object.        
        """
        # Verfiy that host are same
        if self.host != other.host:
            return True

        # Verify that other path is beyond the base user path
        if self.path != other.path[:len(self.path)]:
            return True

        
        return False
