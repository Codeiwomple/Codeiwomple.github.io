"""Build throwaway content to check series, standalone articles and publication boundaries."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def check(tmp):
    posts = tmp / "content/posts"
    posts.mkdir(parents=True)
    out = tmp / "output"

    def post(slug, date, series="", order=None, status="published", archive=False, featured=None):
        lines = [f"Title: {slug}", f"Date: {date}", f"Slug: {slug}",
                 f"Summary: Summary for {slug}.", f"Status: {status}"]
        if series:
            lines += [f"Series: {series.title()}", f"Series_slug: {series}",
                      f"Series_order: {order}", f"Series_label: Part {order}"]
        if featured is not None:
            lines += [f"Featured: {featured}"]
        if archive:
            lines += ["Archived: true"]
        (posts / f"{slug}.md").write_text("\n".join(lines) + "\n\nTemporary test.\n")

    post("early", "2020-01-01", "one", 2, featured="true")
    post("late", "2020-01-02", "one", 10, featured="false")
    post("other", "2020-01-03", "two", 1)
    post("older", "2020-01-04")
    post("newer", "2020-01-05")
    post("private-draft", "2020-01-06", "one", 3, status="draft")
    post("scheduled", "2099-01-07", "one", 4)
    post("unlisted", "2020-01-08", status="hidden")
    post("stashed", "2020-01-09", status="hidden", archive=True)

    subprocess.run([sys.executable, "-m", "pelican", str(posts.parent), "-s",
                    str(ROOT / "pelicanconf.py"), "-o", str(out), "--fatal", "errors"], check=True)

    def page(path):
        return (out / path / "index.html").read_text()

    for html in [page(""), page("series/one")]:
        assert html.index("/early/") < html.index("/late/")
    for route in ("", "series/one", "feed", "2020/01/01/early"):
        assert page(route).count('class="featured">Featured</span>') == 1
    for route in ("series/two", "2020/01/02/late", "2020/01/03/other"):
        assert 'class="featured"' not in page(route)
    assert "/other/" in page("series/two") and "/other/" not in page("series/one")
    assert "/late/" in page("2020/01/01/early") and "/early/" in page("2020/01/02/late")
    assert 'class="neighbours"' not in page("2020/01/03/other")
    assert "/newer/" not in page("") and "/older/" not in page("")
    assert page("feed").index("/newer/") < page("feed").index("/older/")
    assert "/stashed/" in page("archive") and "/unlisted/" not in page("archive")
    assert "/stashed/" not in page("") and "/unlisted/" not in page("")
    assert not any("private-draft" in str(p) or "scheduled" in str(p) for p in out.rglob("*"))
    items = ElementTree.parse(out / "feed.xml").findall("channel/item/title")
    assert {item.text for item in items} == {"early", "late", "other", "older", "newer"}
    print("Featured flag, two series, numeric ordering, neighbours, standalone articles, hidden, draft and future status OK.")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        check(Path(temp))
