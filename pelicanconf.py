from html.parser import HTMLParser
from pathlib import Path

SITENAME = "Codeiwomple"
AUTHOR = "Conor McGough"
TIMEZONE = "Europe/London"
DEFAULT_LANG = "en-GB"
PUBLIC_URL = "https://codeiwomple.github.io"
SITEURL = PUBLIC_URL
THEME = str(Path(__file__).resolve().parent / "theme")
DIRECT_TEMPLATES = ["index", "feed"]
FEED_SAVE_AS = "feed/index.html"
ARTICLE_PATHS = ["posts"]
STATIC_PATHS = ["media"]
PAGE_PATHS = []
ARTICLE_URL = "{date:%Y}/{date:%m}/{date:%d}/{slug}/"
ARTICLE_SAVE_AS = ARTICLE_URL + "index.html"
AUTHOR_SAVE_AS = CATEGORY_SAVE_AS = TAG_SAVE_AS = ""
AUTHORS_SAVE_AS = CATEGORIES_SAVE_AS = TAGS_SAVE_AS = ARCHIVES_SAVE_AS = ""
FEED_ALL_ATOM = None
FEED_ALL_RSS = "feed.xml"
RSS_FEED_SUMMARY_ONLY = True
FEED_APPEND_REF = False
CATEGORY_FEED_ATOM = AUTHOR_FEED_ATOM = TRANSLATION_FEED_ATOM = None
DEFAULT_PAGINATION = False
WITH_FUTURE_DATES = False
TYPOGRIFY = False
PLUGINS = []
MARKDOWN = {"extension_configs": {"markdown.extensions.meta": {},
                                   "markdown.extensions.fenced_code": {},
                                   "markdown.extensions.codehilite": {"guess_lang": False},
                                   "markdown.extensions.tables": {}}, "output_format": "html5"}

class Contents(HTMLParser):
    def __init__(self):
        super().__init__()
        self.entries = []
        self.heading = None

    def handle_starttag(self, tag, attrs):
        if tag in ("h2", "h3", "h4"):
            anchor = dict(attrs).get("id")
            if anchor:
                self.heading = [anchor, ""]

    def handle_data(self, data):
        if self.heading is not None:
            self.heading[1] += data

    def handle_endtag(self, tag):
        if tag in ("h2", "h3", "h4") and self.heading is not None:
            self.entries.append(self.heading)
            self.heading = None

def contents(html):
    parser = Contents()
    parser.feed(str(html))
    return parser.entries

JINJA_FILTERS = {"contents": contents}
AUTHOR_FEED_RSS = CATEGORY_FEED_RSS = TRANSLATION_FEED_RSS = None
