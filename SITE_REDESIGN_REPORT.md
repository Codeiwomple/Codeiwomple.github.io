# Codeiwomple field notebook

The field notebook redesign preserves the ten article bodies from `e43f1c1` byte for byte. No draft, deployment workflow or publication allowlist changed.

## Screenshots

Select an image for the original resolution. The last row shows Episode 2 at the 512,000-step checkpoint with the key held and the door locked.

| View | Desktop · 1440 px | Phone · 390 px |
| --- | --- | --- |
| Homepage | [![Desktop shelf](screenshots/home-1440.png)](screenshots/home-1440.png) | [![Phone shelf](screenshots/home-390.png)](screenshots/home-390.png) |
| Episode 2 | [![Desktop opening](screenshots/episode-2-1440.png)](screenshots/episode-2-1440.png) | [![Phone opening](screenshots/episode-2-390.png)](screenshots/episode-2-390.png) |
| Episode 2 heatmaps | [![Desktop maps](screenshots/maps-1440.png)](screenshots/maps-1440.png) | [![Phone maps](screenshots/maps-390.png)](screenshots/maps-390.png) |

Additional captures cover the series index on [desktop](screenshots/series-1440.png) and [phone](screenshots/series-390.png), and the archive on [desktop](screenshots/archive-1440.png) and [phone](screenshots/archive-390.png).

## Post triage

### Active series · RL diary

| Label | Order | Date | Entry |
| --- | ---: | --- | --- |
| 01 | 1 | 16 Dec 2026 | [Would you get in the rocket?](content/posts/would-you-get-in-the-rocket.md) |
| 02 | 2 | 16 Dec 2026 | [How to earn 16 points without opening a door](content/posts/how-to-earn-16-points-without-opening-a-door.md) |
| Interlude 01 | 2.5 | 17 Dec 2026 | [Are we straying from God’s light?](content/posts/are-we-straying-from-gods-light.md) |

### Active series · Deception experiments

| Label | Date | Title |
| --- | --- | --- |
| 01 | 02 Dec 2026 | [How do you catch a language model in a lie?](https://codeiwomple.github.io/2026/12/02/how-do-you-catch-a-language-model-in-a-lie/) |
| 02 | 02 Dec 2026 | [Can you spot the lie before Llama sends it?](https://codeiwomple.github.io/2026/12/02/can-you-spot-the-lie-before-llama-sends-it/) |
| 03 | 02 Dec 2026 | [What does a neural network learn from a successful bluff?](https://codeiwomple.github.io/2026/12/02/what-does-a-neural-network-learn-from-a-successful-bluff/) |
| 04 | 12 Dec 2026 | [How to debug a neural network with three coloured buttons](https://codeiwomple.github.io/2026/12/12/how-to-debug-a-neural-network-with-three-coloured-buttons/) |

### Active series · Cybersecurity

| Label | Date | Title |
| --- | --- | --- |
| 01 | 16 Apr 2020 | [Try Hack Me – Scripting](https://codeiwomple.github.io/2020/04/16/tryhackme-scripting/) |
| 02 | 24 Jun 2020 | [AES – Part 1 : Overview](https://codeiwomple.github.io/2020/06/24/aes-part-1-overview/) |
| 03 | 18 Mar 2022 | [Writing AES in C++ (FIPS 197)](https://codeiwomple.github.io/2022/03/18/writing-aes-in-c-fips-197/) |

All seven restored entries keep their original URLs, dates, bylines, excerpts and article text. The archive retains the three WordPress-only listings. Those titles have no local article pages.

## Design and publishing

- Add `Featured: true` to a post’s Markdown header to show a gold Featured label on its series row, article header and browser feed. Omit it or set it to `false` to remove the label. The flag leaves reading order and publication status unchanged. The first featured post is Interlude 01.
- Pelican groups published articles by `Series_slug`, sorts numeric `Series_order`, then builds the shelf, `/series/<slug>/`, linked kicker and neighbours. Use `Series` and `Series_label` for display, plus a two-sentence `Series_overview` on one entry. `Sketch` is optional. Standalone posts remain accessible through their own URLs and the feed. The existing approval process still applies.
- The header links to Series. The homepage opens with the short introduction and iPhone game link. Old bookmarks for `/notes/` and `/about/` redirect to the homepage. Archive access stays in the footer and on archived articles. The template moves matching diary kickers above titles at render time.
- The theme uses Episode 2’s warm paper, ink, teal and rust, local Instrument, Spectral and Plex Mono faces, a 65ch reading column, 900px figures, and tinted Lab notes drawers. Phone tables group results by arm. The heatmap adjusts numeral contrast without changing the data or tile colours.

## Verification

| Check | Local result |
| --- | --- |
| Build and links | Pelican 4.12.0, Python 3.12.12. All 164 local targets returned HTTP 200. Checked 28 HTML documents and 88 fragment targets. Zero broken internal links, including the rocket article’s link to the bluff article. |
| Listings | Ten entries across three series, matching homepage and series lists, correct Previous and Next links within each series, ten entries newest first in RSS and its browser view. Zero archived posts on active lists or feeds. Atom, category and tag indexes remain disabled. |
| Future content | A disposable build tested two series, the Featured flag on, off and absent, numeric order 2 before 10, newest-first standalone posts in the feed, a hidden article outside the archive, a draft and a future article. No draft or future page appeared. |
| Browser | Playwright 1.56.0 with Chrome 142.0.7444.59 at 390 × 844 and 1440 × 900. All 16 pages and both homepage redirects passed at both widths, including with drawers open. No horizontal page overflow, JS errors or failed local requests. Chrome and Firefox also passed checks of the shelves, interlude and feed at ten widths from 320 to 1440 px. |
| Instruments | Played all seven diary videos at both widths. Exercised both refund sliders, five frozen decisions, the contact log, score reveal, responsive diagram and the garden-pass and three-button interactives. Checked both results tables against CSVs, plus 70 heatmap grids per width against JSON. Populated cells passed 4.5∶1 text contrast. |

**External links.** The original redesign checks returned 200 for 38 of 43 third-party URLs. Three returned 403 ([MixColumns discussion](https://crypto.stackexchange.com/questions/2402/how-to-solve-mixcolumns), [Fischbacher and Föllmi-Heusi](https://doi.org/10.1111/jeea.12014), [Gneezy](https://doi.org/10.1257/0002828053828662)). [TryHackMe](https://tryhackme.com/room/scripting) returned 429. DNS failed for the [MixColumns PDF](https://www.angelfire.com/biz7/atleast/mix_columns.pdf). These five remain unconfirmed. All original destinations remain intact. Pelican also reports pre-existing empty image alt text in WordPress imports.

## Recheck locally

Run from the site root in a Python 3.12 environment with Google Chrome installed. The evidence ZIP is the same checksum-pinned release asset that Pages supplies. A fresh checkout needs GitHub access to that asset for the complete offline link check.

```sh
python -m pip install -r requirements.txt playwright==1.56.0
test -f garden-pass-evidence.zip || gh api -H 'Accept: application/octet-stream' repos/Codeiwomple/Codeiwomple.github.io/releases/assets/823129331 > garden-pass-evidence.zip
python build.py
python checks/series.py
python checks/links.py
python checks/browser.py /tmp/codeiwomple-captures
python -m http.server 8000 --bind 127.0.0.1 --directory output
```

Open [the local preview](http://127.0.0.1:8000/). The browser check also captures full-length Episode 2 pages outside the site output.
