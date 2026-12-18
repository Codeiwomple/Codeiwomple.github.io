"""Build the public site using only the named articles and their approved media."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent


def copy_item(base, destination, name, prefix):
    path = Path(name)
    if path.is_absolute() or ".." in path.parts or path.parts[:1] != (prefix,):
        raise ValueError(f"Unexpected publication path: {name}")
    source = (base / path).resolve()
    if not source.is_relative_to(base.resolve()) or not source.is_file():
        raise ValueError(f"Missing or external publication file: {name}")
    target = destination / path
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)


def local_evidence(out, article_url):
    """Mirror the Pages artifact locally when the pinned review archive is available."""
    bundle = ROOT / "garden-pass-evidence.zip"
    if not bundle.is_file():
        print("No local garden-pass-evidence.zip. Pages supplies these linked files in CI.")
        return
    # The SHA256 comes from the existing release asset in pages.yml.
    with bundle.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != "6430cb461aad6f1ae670339f76f0fa73cc436a03fd50282aabe79035ffb01d83":
            raise ValueError("Garden-pass evidence checksum mismatch")
        target = out / article_url.lstrip("/")
        with ZipFile(source) as archive:
            archive.extractall(target)
    shutil.copytree(target / "evidence", out / "review/garden-passes/evidence", copy_function=os.link)


def main():
    articles = json.loads((ROOT / "publication.json").read_text())
    names = [row["post"] for row in articles]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate post in publication.json")
    with tempfile.TemporaryDirectory(prefix=".build-", dir=ROOT) as working:
        work = Path(working)
        content = work / "content"
        out = work / "output"
        for row in articles:
            copy_item(ROOT / "content", content, row["post"], "posts")
            for image in row["media"]:
                copy_item(ROOT / "static", content, image, "media")
        subprocess.run([sys.executable, "-m", "pelican", str(content), "-s", str(ROOT / "pelicanconf.py"),
                        "-o", str(out), "--fatal", "errors"], cwd=ROOT, check=True)
        # A CSS processing instruction also gives bookmarked XML a readable browser view.
        rss = out / "feed.xml"
        declaration, body = rss.read_bytes().split(b"?>", 1)
        rss.write_bytes(declaration + b'?>\n<?xml-stylesheet type="text/css" href="theme/rss.css"?>' + body)
        published_reviews = {
            "two-fives": "what-does-a-neural-network-learn-from-a-successful-bluff",
            "garden-passes": "how-do-you-catch-a-language-model-in-a-lie",
            "before-the-letter": "can-you-spot-the-lie-before-llama-sends-it",
        }
        review_urls = {name: f"/2026/12/02/{slug}/" for name, slug in published_reviews.items()}
        review_urls["rocket"] = "/2026/12/16/would-you-get-in-the-rocket/"
        review_urls["doorkey"] = "/2026/12/16/how-to-earn-16-points-without-opening-a-door/"
        review_urls["interlude-01"] = "/2026/12/17/are-we-straying-from-gods-light/"
        review_urls["memory"] = "/2026/12/18/turning-off-the-lights/"
        redirects = {f"review/{name}": url for name, url in review_urls.items()}
        redirects.update({"about": "/", "notes": "/"})
        for path, destination in redirects.items():
            page = out / path / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            label = "Codeiwomple" if destination == "/" else "Read the published article"
            page.write_text(
                '<!doctype html><html lang="en"><meta charset="utf-8"><title>Page moved</title>'
                '<link rel="icon" href="/theme/icon.svg" type="image/svg+xml">'
                f'<link rel="canonical" href="https://codeiwomple.github.io{destination}">'
                f'<meta http-equiv="refresh" content="0;url={destination}">'
                f'<a href="{destination}">{label}</a></html>'
            )
        shutil.copyfile(out / "media/2026/12/before-the-letter/within-condition.svg",
                        out / "review/before-the-letter/within-condition.svg")
        shutil.copyfile(out / "media/2026/12/two-fives/six-dice.svg", out / "review/two-fives/six-dice.svg")
        # Preserve direct links from the unlisted Memory review as well.
        shutil.copytree(out / "media/2026/12/memory", out / "review/memory/media/2026/12/memory", copy_function=os.link)
        local_evidence(out, review_urls["garden-passes"])
        (out / ".nojekyll").touch()
        # Only replace this generated directory, and only after a successful build.
        published = ROOT / "output"
        if published.exists():
            if not (published / ".nojekyll").is_file() or published.is_symlink():
                raise ValueError("output/ is not a generated site directory")
            os.rename(published, work / "previous")
        os.rename(out, published)


if __name__ == "__main__":
    main()
