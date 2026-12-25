import re
from bs4 import BeautifulSoup
from .utils import remove_all_comments, is_url
from .css import parse_css
from .js import parse_js

HTML_TAGS = [
    # --- Standard High-Priority Assets ---
    ("a", "href"),              # Page-to-page links (rewrite relative paths locally)
    ("area", "href"),           # Image map area targets
    ("base", "href"),           # Base URL for resolving relative links
    ("link", "href"),           # External stylesheets, icons, manifests
    ("img", "src"),             # Standard images
    ("img", "srcset"),          # Responsive multi-image definitions
    ("picture", "srcset"),      # Responsive picture element definitions
    ("iframe", "src"),          # Embedded external documents
    ("frame", "src"),           # Legacy frames
    ("embed", "src"),           # External interactive content/plugins
    ("object", "data"),         # Embedded external data/files
    ("video", "src"),           # Video media files
    ("video", "poster"),        # Video preview placeholder image
    ("audio", "src"),           # Audio media files
    ("source", "src"),          # Media source files (for video/audio)
    ("source", "srcset"),       # Responsive sources (for picture element)
    ("script", "src"),          # External JavaScript files
    ("track", "src"),           # Subtitles / Captions (.vtt files)
    
    # --- Inline SVG Dependencies ---
    ("image", "href"),          # SVG embedded images
    ("image", "xlink:href"),    # Legacy SVG embedded images
    ("use", "href"),            # SVG symbol sprite sheets
    ("use", "xlink:href"),      # Legacy SVG symbol sprite sheets
    ("feImage", "href"),        # SVG filter textures
    ("feImage", "xlink:href"),  # Legacy SVG filter textures
    
    # --- Common Data Attributes ---
    ("div", "data-src"),        # Common lazy-loading image attribute
    ("div", "data-url"),
    ("div", "data-href"),
    ("div", "data-link"),
    ("img", "data-src"),        # Common lazy-loading image attribute

    # --- Other Rare Attributes ---
    ("input", "src"),
]

SRCSET_ATTRIB_REGEX = re.compile(r"[0-9wx.,]+")

def parse_srcset(srcset: str) -> set:
    return {
        url
        for url in srcset.split()
        if not SRCSET_ATTRIB_REGEX.fullmatch(url)
    }

def parse_html(*, content: str):

    clean_content = remove_all_comments(content)
    soup = BeautifulSoup(clean_content, "html.parser")
    urls = set()

    for tag, source in HTML_TAGS:

        for finded_tag in soup.find_all(tag.lower()):

            if tag == "style":
                urls = urls | parse_css(clean_content=clean_content)

            elif source == "srcset":
                if finded_tag.has_attr("srcset"):
                    urls = urls | parse_srcset(finded_tag.get(source))

            elif tag == "script" and (finded_tag.string and finded_tag.string.strip()):
                urls = urls | parse_js(clean_content=clean_content)

            else:
                if finded_tag.has_attr(source):
                    url = finded_tag.get(source)

                    if is_url(url):
                        urls.add(url)
    return urls




