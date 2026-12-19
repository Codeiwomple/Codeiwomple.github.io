"""Check the built site including absolute production URLs against a loopback server."""
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread
from urllib.parse import urljoin, urlsplit, unquote
from urllib.request import urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
ORIGIN = "https://codeiwomple.github.io"
DIARY = [
    "/2026/12/16/would-you-get-in-the-rocket/",
    "/2026/12/16/how-to-earn-16-points-without-opening-a-door/",
    "/2026/12/17/are-we-straying-from-gods-light/",
    "/2026/12/18/turning-off-the-lights/",
    "/2026/12/18/my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks/",
    "/2026/12/18/my-son-beat-me-at-my-own-game-the-details/",
]
MARL = [
    "/2026/12/18/the-moving-floor-why-ppo-loses-its-footing-against-another-learner/",
    "/2026/12/19/game-theory-without-the-hollywood-lighting/",
]
DECEPTION = [
    "/2026/12/02/how-do-you-catch-a-language-model-in-a-lie/",
    "/2026/12/02/can-you-spot-the-lie-before-llama-sends-it/",
    "/2026/12/02/what-does-a-neural-network-learn-from-a-successful-bluff/",
    "/2026/12/12/how-to-debug-a-neural-network-with-three-coloured-buttons/",
]
CYBER = [
    "/2020/04/16/tryhackme-scripting/",
    "/2020/06/24/aes-part-1-overview/",
    "/2022/03/18/writing-aes-in-c-fips-197/",
]
SHELVES = {
    "/series/marl-diary/": MARL,
    "/series/rl-diary/": DIARY,
    "/series/deception-experiments/": DECEPTION,
    "/series/cybersecurity/": CYBER,
}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(OUT), **kwargs)

    def log_message(self, *args):
        pass

    def do_GET(self):
        # Chrome seeks with byte ranges, unsupported by SimpleHTTPRequestHandler.
        if not (self.path.endswith(".mp4") and "Range" in self.headers):
            return super().do_GET()
        data = Path(self.translate_path(self.path)).read_bytes()
        start, end = self.headers["Range"].removeprefix("bytes=").split("-")
        start, end = int(start), int(end) if end else len(data) - 1
        self.send_response(206)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
        self.send_header("Content-Length", str(end-start+1))
        self.end_headers()
        try:
            self.wfile.write(data[start:end+1])
        except (BrokenPipeError, ConnectionResetError):
            pass  # Browser switched to another frame.


def serve():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    Thread(target=server.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{server.server_port}"


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.ids = set()
        self.urls = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        for name in ("href", "src", "poster"):
            if a.get(name):
                self.urls.append(a[name])
        if a.get("property") in ("og:image", "og:url"):
            self.urls.append(a["content"])
        if a.get("http-equiv") == "refresh":
            self.urls.append(a["content"].split("url=")[-1])


def check(base):
    pages = {}
    targets = set()
    links = []
    for path in OUT.rglob("*"):
        if not path.is_file() or path.name == ".nojekyll":
            continue
        route = "/" + path.relative_to(OUT).as_posix().removesuffix("index.html")
        targets.add(route)
        if path.suffix == ".html":
            page = pages[route] = Links(path.read_text())
            links.extend((route, url) for url in page.urls)
        if path.suffix in (".css", ".html"):
            links.extend((route, url) for url in re.findall(r"""url\(['"]?([^'"()]+)['"]?\)""",path.read_text()))
    rss = ElementTree.parse(OUT / "feed.xml")
    items = [e.text for e in rss.findall("channel/item/link")]
    listed = [urljoin(ORIGIN + "/", href) for href in pages["/"].urls
              if re.match(r"^\./\d{4}/\d{2}/\d{2}/", href)]
    feed_links = [urljoin(ORIGIN + "/feed/", href) for href in pages["/feed/"].urls
                  if re.match(r"^\.\./\d{4}/\d{2}/\d{2}/", href)]
    assert set(listed) <= set(items) and sorted(items) == sorted(feed_links)
    expected = [link for series in SHELVES.values() for link in series]
    newest = [link for series in SHELVES.values() for link in reversed(series)]
    assert set(expected) | SHELVES.keys() <= pages.keys()
    assert [urlsplit(link).path for link in listed if urlsplit(link).path in expected] == expected
    assert [urlsplit(link).path for link in items if urlsplit(link).path in expected] == newest
    assert not set(expected).intersection(urljoin("/archive/", url) for url in pages["/archive/"].urls)
    links.extend(("/feed.xml", url) for url in items)
    assert not list(OUT.rglob("*.atom*"))
    fragments = set()
    errors = []
    for source, href in links:
        dest = urlsplit(urljoin(ORIGIN + source, href))
        if dest.hostname != urlsplit(ORIGIN).hostname:
            continue
        path = unquote(dest.path).removesuffix("index.html")
        targets.add(path)
        if dest.fragment:
            fragments.add((path, dest.fragment))
            if path not in pages or unquote(dest.fragment) not in pages[path].ids:
                errors.append((source, href, "missing anchor"))
    for path in sorted(targets):
        try:
            with urlopen(base + path, timeout=10) as response:
                assert response.status == 200 and response.read(1)
                while response.read(1024 * 1024):
                    pass
        except Exception as exc:
            errors.append((path, str(exc)))
    assert not errors, errors
    print(f"{len(targets)} local HTTP 200s, {len(pages)} HTML documents, {len(fragments)} anchors. Series order, RSS and archive OK.")


if __name__ == "__main__":
    check(serve())
