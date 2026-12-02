# Codeiwomple

Conor McGough's personal blog. Pelican renders Markdown to static HTML for the personal GitHub Pages site at `https://codeiwomple.github.io/`. The source of a migrated article records its original byline, date, excerpt and WordPress URL. The original date and slug determine its permanent path.

## Preview

Use Python 3.12. From this directory:

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python -m http.server 8000 --bind 127.0.0.1 --directory output
```

Open `http://127.0.0.1:8000/`. Rebuild after editing. Fonts, illustrations, syntax colours and navigation work locally. The migrated WordPress images retain their original alt text, including empty values that Pelican reports during the build.

## Add an approved article

Keep drafts and other working material **outside this repository**, including before the first commit. Put the approved article in `content/posts/`. Start it with Markdown metadata for `Title`, `Author`, `Date` and a permanent `Slug`, followed by a blank line and the body. Supply `Summary` when there is an approved listing excerpt. `Shareimage` takes a path such as `media/2026/12/example.jpg`. Migrated articles can also supply `Source` and `Modified`. Unedited WordPress blocks are valid inside Markdown and retain the original code whitespace.

Add the post's relative path and its assets to `publication.json`. Store the images under `static/media/`. Add those exact paths to the allowlist in `.gitignore`, following an existing post. Build and inspect the page, listing and sharing metadata. The builder stages only the listed posts and their images. Git also ignores new content and media by default.

## Publish the reviewed version

Use a standalone `Codeiwomple/Codeiwomple.github.io` repository for this source directory. Before the first push, review the tracked files and the history you are about to publish. Commit the approved version to `main` and select **Settings → Pages → Source → GitHub Actions**. In **Actions → Publish approved blog**, run the workflow on the reviewed `main` commit. The workflow publishes only the generated `output/` artifact. Pushing a commit alone leaves the current deployment in place. After completion, open the homepage and an article at their public URLs, then check the image and link preview for that article.

The existing Proximity support project has its own repository and workflow.

## Read the blog statistics

Sign in at [codeiwomple.goatcounter.com](https://codeiwomple.goatcounter.com/) for pageviews, estimated visitors, and referring sites. The shared HTML template counts one visible page load on the production blog using GoatCounter’s [documented counting endpoint](https://www.goatcounter.com/help/pixel). It sends the canonical article or page path, title, and referring origin when supplied. Local previews, automated browsers, and visits with Do Not Track or Global Privacy Control enabled are excluded. The raw RSS feed and the separately hosted Proximity project do not load this integration.
