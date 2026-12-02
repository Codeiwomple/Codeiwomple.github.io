"""Build the public site using only the named articles and their approved media."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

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
