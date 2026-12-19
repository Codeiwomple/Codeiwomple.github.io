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


def proximity_videos(out):
    """Only the four recordings come from the checksum-pinned release asset."""
    bundle = ROOT / "proximity.zip"
    if not bundle.is_file() and not os.environ.get("GITHUB_ACTIONS"):
        print("No local proximity.zip. Pages supplies the recordings in CI.")
        return
    folder = Path("media/2026/12/proximity")
    with bundle.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != "27804e56dd411806e6612487929563b45c9215f1c7ef6a51b27400ab4c4d5996":
            raise ValueError("Proximity archive checksum mismatch")
        with ZipFile(source) as archive:
            for name in ("e11_full_raw", "e11_full_hud", "e11_linkedin_reel", "c11_graze_slowmo"):
                archive.extract(str(folder / f"{name}.mp4"), out)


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
        review_urls["proximity"] = "/2026/12/18/my-son-beat-me-at-my-own-game-so-i-trained-25-neural-networks/"
        review_urls["proximity/part-2"] = "/2026/12/18/my-son-beat-me-at-my-own-game-the-details/"
        review_urls["moving-floor"] = "/2026/12/18/the-moving-floor-why-ppo-loses-its-footing-against-another-learner/"
        redirects = {f"review/{name}": url for name, url in review_urls.items()}
        redirects.update({"about": "/", "notes": "/"})
        proximity_videos(out)
        for video in (out / "media/2026/12/proximity").glob("e11_full_*.mp4"):
            media_path = video.relative_to(out)
            redirects[f"review/proximity/{media_path}"] = f"/{media_path}"
        for path, destination in redirects.items():
            page = out / path / "index.html"
            page.parent.mkdir(parents=True, exist_ok=True)
            label = "Codeiwomple" if destination == "/" else "Read the published article"
            page.write_text(
                '<!doctype html><html lang="en"><meta charset="utf-8"><title>Page moved</title>'
                '<link rel="icon" href="/theme/icon.svg" type="image/svg+xml">'
                f'<link rel="canonical" href="https://codeiwomple.github.io{destination}">'
                f'<script>if (location.hash || location.search) location.replace("{destination}"+location.search+location.hash)</script>'
                f'<meta http-equiv="refresh" content="0;url={destination}">'
                f'<a href="{destination}">{label}</a></html>'
            )
        shutil.copyfile(out / "media/2026/12/before-the-letter/within-condition.svg",
                        out / "review/before-the-letter/within-condition.svg")
        shutil.copyfile(out / "media/2026/12/two-fives/six-dice.svg", out / "review/two-fives/six-dice.svg")
        # Preserve direct links from the unlisted Memory review as well.
        shutil.copytree(out / "media/2026/12/memory", out / "review/memory/media/2026/12/memory", copy_function=os.link)
        # Preserve review media links without duplicating the two six-minute recordings.
        for name in ("proximity", "moving-floor"):
            folder = Path("media/2026/12") / name
            alias = out / "review" / name / folder
            shutil.copytree(out / folder, alias, copy_function=os.link, dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("e11_full_*.mp4"))
            if name == "moving-floor":
                os.link(out / folder.parent / "README.md", alias.parent / "README.md")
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
