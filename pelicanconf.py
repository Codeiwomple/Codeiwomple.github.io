from hashlib import sha256
import re
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path

from pelican import signals

SITENAME = "Codeiwomple"
AUTHOR = "Conor McGough"
TIMEZONE = "Europe/London"
DEFAULT_LANG = "en-GB"
PUBLIC_URL = "https://codeiwomple.github.io"
SITEURL = PUBLIC_URL
THEME = str(Path(__file__).resolve().parent / "theme")
SITE_CSS_VERSION = sha256((Path(THEME) / "static/site.css").read_bytes()).hexdigest()[:12]
DIRECT_TEMPLATES = ["index", "feed", "archive"]
ARCHIVE_SAVE_AS = "archive/index.html"
DRAFT_SAVE_AS = DRAFT_LANG_SAVE_AS = ""
# Pelican reads draft.category even with category pages and draft rendering off.
DEFAULT_METADATA = {"category": "Notes"}
FEED_SAVE_AS = "feed/index.html"
ARTICLE_PATHS = ["posts"]
STATIC_PATHS = ["media"]
PAGE_PATHS = ["pages"]
PAGE_URL = "{slug}/"
PAGE_SAVE_AS = PAGE_URL + "index.html"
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

AUTHOR_FEED_RSS = CATEGORY_FEED_RSS = TRANSLATION_FEED_RSS = None


def article_body(article):
    # Early diary entries carry the same label in the body. Render it once in the header.
    if getattr(article, "series", None) and getattr(article, "series_label", None):
        original = f'<p class="kicker">{article.series} / {article.series_label}</p>'
        body = article.content.replace(original, "", 1)
        table_labels = {
            "turning-off-the-lights": ("Main and long corridor scores", "Main test scores by seed"),
            "my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks": ("Flight scoreboard",),
            "my-son-beat-me-at-my-own-game-the-details": (
                "Lessons from earlier episodes", "Five experimental arms", "Test flight scoreboard", "Unity replay audit"),
            "the-moving-floor-why-ppo-loses-its-footing-against-another-learner": (
                "Biased Rock-Paper-Scissors results", "Kuhn Poker results", "Betting and calling rates"),
        }
        for label in table_labels.get(article.slug, ()):
            body = body.replace("<table>", f'<table tabindex="0" aria-label="{label}">', 1)
        return body
    return article.content


JINJA_FILTERS = {"contents": contents, "article_body": article_body}


def assemble_notebook(generator):
    """Index only the published, current-language articles supplied by Pelican."""
    shelves = {}
    for post in generator.articles:
        if not getattr(post, "series", None):
            continue

        slug = post.metadata.get("series_slug", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid Series_slug in {post.slug}")
        shelf = shelves.setdefault(slug, dict(name=post.series, slug=slug, entries=[], overview=""))
        if post.series != shelf["name"]:
            raise ValueError(f"Conflicting Series names for {slug}")
        if not post.metadata.get("series_label") or not post.metadata.get("series_order"):
            raise ValueError(f"Missing Series_label or Series_order in {post.slug}")
        post.order_key = Decimal(post.series_order)
        if not post.order_key.is_finite():
            raise ValueError(f"Invalid Series_order in {post.slug}")
        shelf["entries"].append(post)
        if post.metadata.get("series_description"):
            shelf["description"] = post.series_description
        if post.metadata.get("series_overview"):
            shelf["overview"] = post.series_overview

    for shelf in shelves.values():
        entries = shelf["entries"]
        entries.sort(key=lambda article: article.order_key)
        if len({post.order_key for post in entries}) != len(entries):
            raise ValueError(f"Duplicate Series_order in {shelf['slug']}")
        for i, post in enumerate(entries):
            post.previous_entry = entries[i - 1] if i else None
            post.next_entry = entries[i + 1] if i + 1 < len(entries) else None

    generator.context.update(
        shelves=list(shelves.values()),
        archived_notes=[post for post in generator.hidden_articles
                        if post.metadata.get("archived", "").lower() == "true"],
    )


def write_series(generator, writer):
    for shelf in generator.context["shelves"]:
        url = f"series/{shelf['slug']}/"
        writer.write_file(url + "index.html", generator.get_template("series"),
                          generator.context, shelf=shelf, url=url)


signals.article_generator_finalized.connect(assemble_notebook, weak=False)
signals.article_writer_finalized.connect(write_series, weak=False)
