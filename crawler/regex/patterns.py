# fmt: off
import re
from .groups import Group, Join

FLAGS = re.X | re.I
EXT = r"""(?:
    html?|css|js|txt|php|md
    |json|xml|csv|pdf|webp
    |png|jpeg|jpg|svg|gif
    |mp4|webm|mp3|wav
)"""

NOT_EQUAL_TO   = r"(?!{})"
EQUAL_TO       = r"(?={})"
SLASHES        = r"/+"

PROTOCOL       = r"(?:http|ftp)s?"
PROTOCOL_END   = rf":{SLASHES}"

HOST_NAME      = r"(?:[\-\w]+\.)+"
HOST_EXT       = r"[a-z0-9]+"
HOST           = HOST_NAME + NOT_EQUAL_TO.format(EXT) + HOST_EXT

PORT           = r"\d+"

FILE_NAME      = r"[%.@&=+,!\-\w()[\]]*\."
FILE_EXT       = r"[a-z]+"


PATH_CLASS     = r"[@.&=+,%\-\w]+"
PATH_NOT_EQUAL = rf"(?!{FILE_NAME}{EXT}(?:\?|$|\#))"
PATH_START     = rf"(?:{SLASHES}{PATH_NOT_EQUAL}{PATH_CLASS})*"
PATH_END       = rf"(?=(?:\?|{SLASHES}|$|\#))"
PATH_LAST      = r"/*"

PARAMS         = r"\?(?:&?\w+=[%,\-+\w.:]+)+"

FRAGMENT       = r"\#[%\-\w]+"


# ==============================================================================
# GROUPING PATTERNS
# ==============================================================================


URL_GROUPS = [
    Group(name="PROTOCOL", pattern=[PROTOCOL], after=PROTOCOL_END),
    Group(name="HOST", pattern=[HOST]),
    Group(pattern=[Group(name="PORT", pattern=[PORT], before=":")], after="?", is_capture=False),
    Group(pattern=[Group(name="PATH", pattern=[PATH_START, PATH_END, PATH_LAST])], after="?", is_capture=False),
    Group(pattern=[Group(name="FILENAME", pattern=[FILE_NAME, FILE_EXT])], after="?", is_capture=False),
    Group(pattern=[Group(name="PARAMS", pattern=[PARAMS])], after="?", is_capture=False),
    Group(pattern=[Group(name="FRAGMENT", pattern=[FRAGMENT])], after="?", is_capture=False)
]


URL_REGEX = "".join(group.compile() for group in URL_GROUPS)
URL_REGEX = re.compile(URL_REGEX, flags=FLAGS)

# ==============================================================================
# TYPE PATTERNS
# ==============================================================================

RELATIVE_URLS_GROUP = Join(pattern=[
    f"{PATH_START[:-1]}+{PATH_END}",                                # SLASH_PATH
    r"(?P<DOTS>(?:\.{1,2}(?:/+|$))+)",                              # DOT_PATH
    f"{FILE_NAME}{EQUAL_TO.format(EXT)}{FILE_EXT}",                 # FILENAME
    Group(pattern=[PATH_CLASS, PATH_END, SLASHES], is_capture=False)# UNSLASH_PATH

], is_capture=False)


RELATIVE_URLS_REGEX = re.compile(RELATIVE_URLS_GROUP.compile(), flags=FLAGS)
# ==============================================================================
# BASE VALIDATION PATTERNS
# ==============================================================================

FILTER_PATTERNS = {
    "HOST"     : re.compile(HOST, flags=FLAGS),
    "PATH"     : re.compile(PATH_CLASS, flags=FLAGS),
    "FILENAME" : re.compile(FILE_NAME + EQUAL_TO.format(EXT) + FILE_EXT, flags=FLAGS),
}

# ==============================================================================
# PARSER PATTERNS
# ==============================================================================
OUT_QUOTES  =  r"('|\")(?P<URL>{})\1"

CSS_BODY    =  OUT_QUOTES.format(r"\S+")
CSS_URL     =  r"""
                 url\(
                     \s*{CSS_BODY}\s*
                 \)
                 """.format(CSS_BODY=CSS_BODY)
CSS_URL     =  re.compile(CSS_URL, flags=FLAGS)


JS_BODY     =  PROTOCOL + PROTOCOL_END + r"\S+"
JS_URL      =  OUT_QUOTES.format(JS_BODY)
JS_URL      =  re.compile(JS_URL, flags=FLAGS)

# ==============================================================================
# COMMENTS PARSING PATTERNS
# ==============================================================================

SINGLE_QUOTED_STRING = r"'(?:\\[\s\S]|[^'\\])*'"
DOUBLE_QUOTED_STRING = r'"(?:\\[\s\S]|[^"\\])*"'
JS_REGEX_LITERALS = r"/(?![*+?])(?:\\.|[^/\\\r\n])+/[gimsuy]*"
MULTI_LINE_COMMENT = r"/\*[\s\S]*?\*/"
SINGLE_LINE_COMMENT = r"//.*"

ESCAPED_CH = r"\\[\s\S]"
JS_TEMPLATE_LITERALS_CLASS = r"[^`\\]"

JS_TEMPLATE_LITERALS = Join(
    pattern=[
        ESCAPED_CH,
        Join(
            pattern=[
                ESCAPED_CH,
                JS_TEMPLATE_LITERALS_CLASS
            ],
            before=r"\${\s*`",
            after=r"*`\s*}",
            is_capture=False
        ),
        JS_TEMPLATE_LITERALS_CLASS
    ],
    before=r"`",
    after=r"*`",
    is_capture=False
)


CSS_COMMENT = Join(
    pattern=[
        Join(pattern=[SINGLE_QUOTED_STRING, DOUBLE_QUOTED_STRING]),
        MULTI_LINE_COMMENT
    ],
    group=False
)

JS_COMMENT = Join(
    pattern=[
        Join(
            pattern=[
                SINGLE_QUOTED_STRING,
                DOUBLE_QUOTED_STRING,
                JS_TEMPLATE_LITERALS,
                JS_REGEX_LITERALS
            ]
        ),
        MULTI_LINE_COMMENT,
        SINGLE_LINE_COMMENT
    ],
    group=False
)


CSS_COMMENT_REGEX = re.compile(CSS_COMMENT.compile(), flags=FLAGS)
JS_COMMENT_REGEX = re.compile(JS_COMMENT.compile(), flags=FLAGS)

# ==============================================================================
# CSS URL PARSING PATTERN
# ==============================================================================

UNQUOTE_URL_GROUP = Join(
    pattern=[
        r"\\(?:[0-9a-fA-F]{1,6})\s?",
        r"\\[^\r\n]",
        r"""[^\s()'"]"""
    ], 
    is_capture=False,
    after="+"
)

SINGLE_QUOTED_URL_GROUP = Join(
    pattern=[
        r"\\[^\r\n]",
        r"[^'\r\n\\]"
    ],
    is_capture=False,
    after="*"
)

DOUBLE_QUOTED_URL_CLASS = Join(
    pattern=[
        r"\\[^\r\n]",
        r'[^"\r\n\\]'
    ],
    is_capture=False,
    after="*"
)

CSS_URL_ATTRIB_GROUP = Join(
    pattern=[
        Group(name="URL1", pattern=[SINGLE_QUOTED_URL_GROUP], before=r"(?P<QU1>')", after=r"(?P=QU1)"),
        Group(name="URL2", pattern=[DOUBLE_QUOTED_URL_CLASS], before=r'(?P<QU2>")', after=r'(?P=QU2)'),
        Group(name="URL3", pattern=[UNQUOTE_URL_GROUP]),
    ],
    before=r"url\(\s*",
    after=r"\s*\)",
    is_capture=False
)


CSS_IMPORT_ATTRIB_GROUP = Join(
    pattern=[
        Group(name="URL4", pattern=[SINGLE_QUOTED_URL_GROUP], before=r"(?P<QI1>')", after=r"(?P=QI1)"),
        Group(name="URL5", pattern=[DOUBLE_QUOTED_URL_CLASS], before=r'(?P<QI2>")', after=r'(?P=QI2)'),
        Group(name="URL6", pattern=[UNQUOTE_URL_GROUP]),
    ],
    before=r"@import\s+(?!url)",
    is_capture=False
)


STRING = Join(
    pattern=[
        SINGLE_QUOTED_STRING,
        DOUBLE_QUOTED_STRING
    ]
)


CSS_URL_GROUP = Join(
    pattern=[
        STRING,
        CSS_URL_ATTRIB_GROUP,
        CSS_IMPORT_ATTRIB_GROUP
    ],
    is_capture=False
)

CSS_URL_REGEX = re.compile(CSS_URL_GROUP.compile(), flags=FLAGS)

# ==============================================================================
# JS URL PARSING PATTERN
# ==============================================================================
ADD_SIGN = r"\s*\+\s*" # Matches the sign '+'

JS_TEMPLATE_LITERALS_STRING_FINDER = Join(
    pattern=[
        ESCAPED_CH,
        Join(
            pattern=[
                ESCAPED_CH,
                JS_TEMPLATE_LITERALS_CLASS
            ],
            before=r"\${\s*`",
            after=r"*`\s*}",
            is_capture=False
        ),
        JS_TEMPLATE_LITERALS_CLASS
    ],
    before=r"`",
    after=r"*`",
    is_capture=False
)

JS_SINGLE_QUOTED_STRING_FINDER = Join(
    pattern=[
        ESCAPED_CH,
        r"[^'\\]"
    ],
    before=r"'",
    after=r"*'",
    is_capture=False
)
JS_DOUBLE_QUOTED_STRING_FINDER = Join(
    pattern=[
        ESCAPED_CH,
        r'[^"\\]'
    ],
    before=r'"',
    after=r'*"',
    is_capture=False
)

JS_STRING_FINDER = Join(
    pattern=[
        Join(
            pattern=[
                JS_TEMPLATE_LITERALS_STRING_FINDER,
                JS_SINGLE_QUOTED_STRING_FINDER,
                JS_DOUBLE_QUOTED_STRING_FINDER
            ],
            is_capture=False
        ),
        ADD_SIGN
    ],
    after="+",
    is_capture=False
)

JS_STRING_FINDING_REGEX = re.compile(JS_STRING_FINDER.compile(), flags=FLAGS)

RM_STRING_ADD_SIGN = f"""[`'"]{ADD_SIGN}[`'"]"""
RM_STRING_ADD_SIGN = re.compile(RM_STRING_ADD_SIGN, flags=FLAGS)

# ==============================================================================
# CLEANING URL PATTERNS
# ==============================================================================

DECODE_OR_ENCODE = re.compile(r"\\(?:(?P<ENCODE>[^0-9a-fA-F])|(?P<DECODE>[0-9a-fA-F]{1,6})[ \t\r\n\f]?)")
URI_SCHEME = re.compile(r"(?:http|ftp)s?|([a-zA-Z]+:)", flags=FLAGS)
DECODE_ESCAPE = re.compile(r"\\(.)")