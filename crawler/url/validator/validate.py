from string import ascii_letters, digits, hexdigits
from dataclasses import dataclass
from ...models.url import Url
from  .source_model import Source
from crawler.exceptions import UrlError

GEN_DELIMS  = ":/?#[]@"
SUB_DELIMS  = "!"  "$"  "&"  "'"  "("  ")"  "*"  "+"  ","  ";"  "="
UNRESERVED  = ascii_letters + digits + "-"  "."  "_"  "~"
RESERVED    = GEN_DELIMS + SUB_DELIMS

SCHEMES = {
    "http", "https"
}
SCHEME_PORTS = {
    "80", "443"
}
FILE_EXTENSIONS = [
    # Core markup, web docs & feeds
    ".html", ".htm", ".xhtml", ".xht", ".shtml", ".mhtml", ".mht",
    ".xml", ".xsl", ".xslt", ".rss", ".atom", ".rdf", ".opml", ".svg",
    ".md", ".markdown", ".mdx", ".rst", ".asciidoc", ".adoc", ".txt", ".text",

    # Stylesheets, scripts, manifests & web data
    ".css", ".scss", ".sass", ".less",
    ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".wasm",
    ".json", ".jsonld", ".json5", ".webmanifest", ".map",
    ".yaml", ".yml", ".toml", ".csv", ".tsv", ".ini", ".log",

    # Server-side / template docs often seen in URLs
    ".php", ".phtml", ".asp", ".aspx", ".jsp", ".jspx", ".cgi", ".pl", ".py", ".rb",

    # Portable & office documents linked on the web
    ".pdf", ".rtf", ".epub", ".mobi", ".azw", ".azw3", ".fb2", ".djvu", ".ps",
    ".doc", ".docx", ".dot", ".dotx", ".docm",
    ".xls", ".xlsx", ".xlt", ".xltx", ".xlsm", ".csv",
    ".ppt", ".pptx", ".pot", ".potx", ".pptm",
    ".odt", ".ods", ".odp", ".odg", ".rtf",

    # Web images
    ".png", ".jpg", ".jpeg", ".jpe", ".jfif", ".gif", ".webp", ".avif",
    ".apng", ".bmp", ".ico", ".cur", ".tif", ".tiff", ".heic", ".heif",

    # Web audio & video
    ".mp3", ".m4a", ".aac", ".ogg", ".oga", ".opus", ".wav", ".flac", ".weba", ".mid", ".midi",
    ".mp4", ".m4v", ".webm", ".ogv", ".mov", ".avi", ".wmv", ".mpeg", ".mpg", ".3gp", ".ts", ".m3u8", ".mpd",

    # Web fonts
    ".woff", ".woff2", ".ttf", ".otf", ".eot",

    # Archives & packages
    ".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar", ".zst", ".apk", ".dmg", ".iso",
]


@dataclass
class Chars:
    SCHEME = ascii_letters + digits + ".-+"
    HOSTNAME = ascii_letters + digits + ".-"
    IPV6 = hexdigits + ":."
    IPV4 = digits + "."
    PORT = digits
    PATH = UNRESERVED + SUB_DELIMS + ":@%/[]"
    QUERY = UNRESERVED + SUB_DELIMS + ":@%/?&"
    FRAGMENT = UNRESERVED + SUB_DELIMS + ":@%/?#"

@dataclass
class Delimiter:
    SCHEME = ":"
    HOSTNAME = ":/?#"
    IPV6 = "]/?#"
    PORT = "/?#"
    PATH = "?#"
    QUERY = "#"
    FRAGMENT = ""

class UrlParse:
    # ------------------------------------------------------------------------------
    # Dunder Methods
    # ------------------------------------------------------------------------------

    def __init__(self, source: str, raw = None, base_url: str = None):
        self.source = Source(source)
        self.pos = 0
        self.data = {}
        self.start = 0
        self.part = None
        
        if raw is None:
            self.raw = source
        else:
            self.raw = raw

        if base_url is None:
            self.base_url = source
        else:
            self.base_url = base_url
            


    # ------------------------------------------------------------------------------
    # Wrappers
    # ------------------------------------------------------------------------------

    def wraps(func):
        def wrapper(self, *args, **kwargs):
            # Before: Store the current start and part
            before_start = self.start
            before_part = self.part

            # Set the start and part for the function
            self.start = self.pos
            self.part = func.__name__.upper()
            result = func(self, *args, **kwargs)

            # After: Set the old function start and part
            self.start = before_start
            self.part = before_part
            return result
        
        return wrapper

    # ------------------------------------------------------------------------------
    # Utils
    # ------------------------------------------------------------------------------
    def is_end(self):
        if self.pos >= len(self.source):
            return True
        return False

    def peek(self):
        if not self.is_end(): return self.source[self.pos]

    def advance(self):
        self.pos += 1
            
    def add(self):
        value = self.chars()
        part = self.part

        if part == "SCHEME":
            value = value.lower()
        
        elif part == "HOSTNAME":
            value = self.encode_upper(value.lower())
            part = "HOST"

        elif part == "IPV6":
            value = value.upper()
            part = "HOST"

        self.data[part] = value

    def peek_next(self):
        if (self.pos + 1) < len(self.source): return self.source[self.pos + 1]

    def chars(self) -> str:
        return self.source[self.start : self.pos]

    def error(self, msg: str, info: str):
        raise UrlError(
            self.part, msg, repr(info)
        )

    def consume(self, chars: str):
        """
        Equal against the provided chars in order.
        if any character does not match there is raised an error.
        otherwise consumes all characters.
        """
        for char in chars:

            if self.is_end():
                self.error(
                    msg="Unexpected url end.",
                    info="END"
                )

            elif self.peek() != char:
                self.error(
                    msg="Url current character did not match the consume character.",
                    info=self.peek()
                )

            # Otherwise consume the char.
            self.advance()

    def split(self, sep: str, chars: str | None = None) -> list[str]:
        """
        Separate the chars on provided separator but include the separator with it.
        """
        if chars is None:
            chars = self.chars()

        if not isinstance(chars, str):
            raise SyntaxError(f"Split chars only accept type str. {chars!r}")
        
        splits = []
        start = 0
        for pos, char in enumerate(chars):
            if char == sep:
                if pos != start:
                    splits.append(chars[start:pos])

                splits.append(char)
                start = pos + 1


        if char != ".":
            splits.append(chars[start:])

        return splits

    def ishex(self, value, /):
        for v in value:
            if not v in hexdigits:
                return False
        return True
    
    def consume_part(
            self, may_end: bool = True
        ):
        """
        Consume url parts like (Scheme, Hostname and more) and
        validate against its class characters (Chars.SCHEME) and encode and decode the characters
        base on rules.
        """

        delimiter = getattr(Delimiter, self.part)   # Delimiter of running part
        chars = getattr(Chars, self.part)           # Allowed chars of running part

        while self.peek() not in delimiter:

            # Skip ascii letters for hostname, it is encoded later
            if self.part == "HOSTNAME" and not self.peek().isascii():
                self.advance()

                if self.is_end():
                    return
                
                continue

            if self.part in {"SCHEME", "HOSTNAME", "PORT", "IPV6"}:
                if self.peek() == "%":
                    self.decode(all=True)
              
            # Percent encoding can only contain in these parts.
            if self.part in {"PATH", "QUERY", "FRAGMENT"}:

                if self.peek() == " " or not self.peek().isascii():
                    self.encode()

                if self.peek() == "%":
                    self.decode()


            # Verifying letter.
            if self.peek() not in chars:
                self.error(
                    msg=f"Url {self.part.lower()} contains invalid character.",
                    info=self.peek()
                )

            if not self.peek_next():

                if not may_end:
                    self.error(
                        msg="Unexpected url end.",
                        info="END"
                    )

                else:
                    self.advance()
                    return
            else:
                self.advance()

    # ------------------------------------------------------------------------------
    # Encoders and Decoders
    # ------------------------------------------------------------------------------
    def quote(self, hex):
        """Add '%' before each two hex digits"""
        return (
            "%"
            + "%".join((
                hex[x : x+2]
                for x in range(0, len(hex), 2)
            ))
        )

    def encode(self):
        """
        Percent encode non-ascii letters and spaces
        """
        self.source[self.pos : self.pos+1] = self.quote(self.peek().encode().hex().upper())

    def decode(self, all: bool = False):
        """
        Decode the percent encoded characters in range of (A-Za-z0-9)
        and also validate the encoding but all is True then decode every percent encoding.
        """

        hex = self.source[self.pos+1 : self.pos+3]
        
        if len(hex) != 2:
            self.error(
                msg=f"Url {self.part.lower()} missing encoded character.",
                info=hex
            )

        try:
            hex = int(hex, 16)
        except:
            self.error(
                msg=f"Url {self.part.lower()} contains invalid percent encoding.",
                info=hex
            )
 
        if hex == 0x00:
            self.error(
                msg="Url contains null encoding.",
                info=hex
            )

        if all is True:
            self.source[self.pos : self.pos+3] = chr(hex)
            return
        
        if (
            0x41 <= hex <= 0x5A     # A-Z
            or 0x61 <= hex <= 0x7A  # a-z
            or 0x30 <= hex <= 0x39  # 0-9
            or hex in {0x2D, 0x2E, 0x5F, 0x7E} # [-._~]
        ):
            # Replace hexdigits with str.
            self.source[self.pos : self.pos+3] = chr(hex)

        else:
            # Otherwise uppercase the hexdigits
            self.source[self.pos+1 : self.pos+3] = self.source[self.pos+1 : self.pos+3].upper()

    def encode_upper(self, chars: list[str] | str):
        """
        Replace lower case percent encoded hexdigits with upper case
        """
        if isinstance(chars, str):
            chars = list(chars)

        i = 0
        while i < len(chars):

            if chars[i] == "%":
                # Upper case the next two digits.
                for x in range(i+1, i+3):
                    chars[x] = chars[x].upper()
                    i = x
            else:
                i += 1

        return "".join(chars)

    # ==============================================================================
    # PARSERS
    # ==============================================================================

    @wraps   
    def scheme(self):
        """
        Validate scheme base on the pattern: ALPHA *( ALPHA / DIGIT / "+" / "-" / "." )
        """
        if self.is_end() or not self.peek().isalpha():
            self.error(
                "Url scheme must start with alphabetic character.", self.peek()
            )

        # Consume scheme characters
        self.consume_part(False)

        scheme = self.chars()

        # Check: is allowed scheme
        if scheme.lower() not in SCHEMES:
            self.error(
                msg="Invalid url scheme.",
                info=self.chars()
            )

        self.add()

        self.consume(":")
           
    # ------------------------------------------------------------------------------
    # HOST Parser
    # ------------------------------------------------------------------------------
    @wraps
    def ipv6(self):
        """
        Validate the ipv6 address base on its rules.
        - A host identified by an IPv6 literal address is represented inside
        the square brackets without a preceding version flag.
        - An IPv6 is 128 bits address consist of 8 groups separated by colon ':'
        - Each group is 16 bits having 0-4 hexdigits.
        """
        self.consume("[")

        if self.is_end():
            self.error(
                msg="Url Ipv6 address is missing.",
                info=self.source
            )

        if self.peek().lower() == "v": # version flag
            self.error(
                msg="Url ipv6 future address mechanism is not supported.",
                info=self.source
            )

        self.consume_part(False) # False mean that it must not end before delimiter

        self.consume("]")

        address = self.chars()

        if address == "[]":
            self.error(
                msg="Url ipv6 is empty.",
                info=address
            )

        if address.count("::") > 1:
            self.error(
                msg="Url ipv6 address contains multiple colon compression.",
                info=address
            )

        if ":::" in address:
            self.error(
                msg="Url ipv6 address must not contain empty label after colon compression.",
                info=address
            )

        groups = address[1:-1].split(":")
        compression = "::" in address

        # Last 32 bits of address is either (hex16 ":" hex16 / IPv4address)
        # ipv4 takes last 2 groups or 32 bits of ipv6.
        if_ipv4 = 0

        # is ipv4 address
        if "." in groups[-1]:
            self.ipv4(groups[-1])
            if_ipv4 = 2
            groups = groups[:-1]

        total_groups = len(groups) + if_ipv4

        if total_groups > 8:
            self.error(
                msg="Url ipv6 address contains more than 8 groups.",
                info=address
            )

        elif not compression and total_groups != 8:
            self.error(
                msg="Url ipv6 address does not contain 8 groups.",
                info=address
            )

        for group in groups:
            # Skip compressed group.
            if not group:
                continue

            if not self.ishex(group):
                self.error(
                    msg="Url ipv6 address contains invalid character.",
                    info=group
                )
            
            if len(group.lstrip("0")) > 4:
                self.error(
                    msg="Url ipv6 address group contains more than 4 digits.",
                    info=group
                )
            
        self.add()
                   
    @wraps
    def ipv4(self, ipv4_address: str):
        """
        Accept the ipv4 address and split into four groups
        after spliting into groups validate each of the group.
        """

        groups = ipv4_address.split(".")

        if len(groups) != 4:
            self.error(
                "Url ipv4 address does not contains exactly 4 groups.", ipv4_address
            )

        for group in groups:
            if group == "":
                self.error(
                    "Url ipv4 address contains emtpy group.", group
                )

            if not group.isdigit():
                self.error(
                    "Url ipv4 address group contains invalid number.", group
                )

            if not (0 <= int(group) <= 255):
                self.error(
                    "Url ipv4 address contains invalid group.", group
                )

    @wraps
    def hostname(self):

        self.consume_part()

        # Get the consumed part (hostname or ipv4 address)
        hostname = self.chars()

        if hostname == "localhost":
            self.add()
            return

        elif hostname.isdigit():
            if 0 <= int(hostname) <= 4294967295:
                self.add()
                return
            else:
                self.error(
                    msg="Url ipv4 number is invalid.",
                    info=hostname
                )
        
        elif hostname.replace(".", "").isdigit():
            self.ipv4(hostname)
            self.add()
            return

        # Get hostname splitted by '.' and including '.'
        labels = self.split(".")
        
        if len(labels) < 3:
            self.error(
                "Url hostname missing extension.", hostname
            )

        if len(hostname) > 253:
            self.error(
                "Url hostname is greater than allowed characters.", hostname
            )


        for pos, label in enumerate(labels):

            if label == ".":
                # Raise error for empty label
                if pos+1 < len(labels) and labels[pos+1] == ".":
                    self.error(
                        msg="Url hostname has empty label.",
                        info=hostname
                    )

                # Otherwise dot
                else:
                    continue
            
            if len(label) > 63:
                self.error(
                    "Url hostname label is greater than allowed characters.", label
                )

            if not (label[0] + label[-1]).isalnum():
                self.error(
                    "Url host label must start and end with alphnumeric character.", label
                )

            # Encode non-ascii letters with idna encoding.
            if not label.isascii():
                labels[pos] = label.encode("idna").decode("ascii")

        # Replace hostname chars with 'idna' encoded hostname for non-ascii chars.
        self.source[self.start : self.pos] = "".join(labels)
        self.pos += (len("".join(labels))- len(hostname))

        self.add()
         
    @wraps
    def host(self):

        if self.is_end():
            raise self.error("URL missing host.", self.source)

        # IPV6 address
        if self.peek() == "[":
            self.ipv6()

        # Hostname or IPV4 address
        elif self.peek().isalnum():
            self.hostname()

        # Invalid address
        else:
            raise self.error("Url host must be one of these (hostname, ipv4 address or ipv6 address).", self.peek())

        # Verify the end of the hostname
        if not self.is_end() and self.peek() not in Delimiter.HOSTNAME:
            self.error(
                msg="Url host contains invalid characters.",
                info=self.source
            )

    # <---- END HOST PART ----->

    @wraps
    def port(self):
        if self.peek() == ":":

            self.consume(":")

            # Check before calling consume part
            if self.is_end():
                return 
            
            self.start = self.pos
            self.consume_part()

            port = self.chars()

            if not port or port in SCHEME_PORTS:
                return
            
            if not (0 < int(port) <= 65535):
                raise UrlError("Url port is invalid.")
            
            self.add()
 
    @wraps
    def path(self):
        if self.peek() == "/":
            self.consume("/")

            if self.is_end():
                self.add()
                return
            
            self.consume_part()

            path = self.chars()

            # Extract file name from path       
            file_index = path.rfind("/")
            file = path[file_index + 1:]
            
            if file[file.rfind("."):] in FILE_EXTENSIONS:
                self.data["PATH"] = path.removesuffix(file)
                self.data["FILE"] = file
            else:
                self.data["PATH"] = path

    @wraps
    def query(self):
        if self.peek() == "?":
            self.consume("?")
            self.start = self.pos

            if self.is_end():
                return

            self.consume_part()

            query = self.chars()

            queries = [
                x 
                for x in query.split("&")
            ]
            if queries:
                self.data["QUERY"] = queries

    @wraps
    def fragment(self):
        if self.peek() == "#":
            self.consume("#")

            if self.is_end():
                return
            
            self.consume_part()
            self.add()

    def userinfo(self):
        # Check credentials in url if contains raise error
        for char in self.source[self.pos:]:

            # Check for the terminator.
            if char in "/?#":
                return
            
            # Otherwise if @ before authority terminator.
            # then raise error.
            elif char == "@":
                self.error(
                    msg="Url contains credentials",
                    info=self.source
                )

    @wraps
    def authority(self):
        """
        Validate the authorithy components (HOST, PORT)
        and does not accept credentials urls
        """
        self.consume("//")

        # Credentials are not accpected if present in the url
        self.userinfo()
        self.host()
        self.port()

    def validate(self) -> Url:
        self.scheme()
        self.authority()
        self.path()
        self.query()     
        self.fragment()

        return Url(self.data, self.raw, self.base_url)


def validate_urls(urls, base_url):
    valid_urls = []
    for raw, url in urls:
        try:
            valid_urls.append(
                UrlParse(url, raw, base_url).validate()
            )
        except (UrlError, Exception):
            continue

    return valid_urls