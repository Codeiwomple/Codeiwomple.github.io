"""Run after build.py with Playwright and local Chrome. Screenshots stay outside output/."""
import csv
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from links import DECEPTION, DIARY, MARL, ORIGIN, OUT, SHELVES, serve

SHOTS = Path(sys.argv[1] if len(sys.argv) > 1 else "screenshots")
MEDIA = OUT / "media/2026/12/doorkey"
SERIES = "/series/rl-diary/"


def shot(subject, name, width, **kwargs):
    subject.screenshot(path=SHOTS / f"{name}-{width}.png", animations="disabled", **kwargs)


def check_videos(page, width):
    for player in page.locator("video").all():
        info = player.evaluate("""async v => {
            v.muted = true;
            await v.play();
            await new Promise(done => setTimeout(done, 200));
            v.pause();
            return [v.currentSrc, v.currentTime, v.videoWidth, !!v.querySelector('source[media]')]
        }""")
        src, time, pixels, variant = info
        assert time > 0 and pixels > 0, src
        assert ("-phone.mp4" in src) == ((variant or "hook_b_vs_c" in src) and width < 600)
    return page.locator("video").count()


def rocket(page, width):
    assert page.locator(".footlog tbody tr").count() == 3
    for i, expected in enumerate(("24.20", "7.60")):
        bill = page.locator(".bill").nth(i)
        bill.locator("summary").click()
        bill.locator("input").fill("100")
        assert expected in bill.locator(".lead").inner_text()
    for i, expected in enumerate(("Coast", "Main", "Coast", "Right", "Main")):
        page.select_option(".instrument select", str(i))
        assert page.locator(".best").inner_text().startswith(expected)
    assert check_videos(page, width) == 5


def doorkey(page, width):
    table = page.locator(".prose>table").evaluate_all(
        "ts=>ts.map(t=>Array.from(t.tBodies[0].rows,r=>Array.from(r.cells,c=>c.textContent)))")
    assert [len(t) for t in table] == [4, 12, 6]
    with (MEDIA / "final.csv").open() as f:
        final = {(r['arm'], r['mode']): r for r in csv.DictReader(f)}
    for name, mode, *numbers in table[1]:
        r = final[name[0], mode]
        assert numbers == [r['solves'], f"{float(r['rate']):.1%}", f"{float(r['steps']):.1f}", f"{int(r['repeat_pickups']):,}"]
    with (MEDIA / "test_summary.csv").open() as f:
        runs = {(r['arm'], r['seed'], r['mode']): r for r in csv.DictReader(f)}
    for name, *scores in table[2]:
        assert scores == [' / '.join(runs[name[0], s, m]['solves'] for m in ['greedy', 'sampled'])
                          for s in ['11', '29', '47', '73', '101']]
    assert check_videos(page, width) == 2
    page.locator("#dk2-reveal summary").click()
    page.locator("#dk2-film").evaluate("v => v.currentTime = v.duration")
    page.wait_for_function("document.querySelector('#dk2-score').textContent.includes('16.000')")
    assert '0.986' in page.locator("#dk2-score").text_content()
    assert page.locator('.dk2-elevation svg').get_attribute('viewBox') == ('0 0 396 680' if width == 390 else '0 0 760 340')
    data = json.loads((MEDIA / 'heatmaps.json').read_text())
    for i, step in enumerate(data['checkpoints']):
        page.locator('#dk2-scrub').fill(str(i))
        for mode in ['value', 'visits', 'visits_any']:
            page.select_option('#dk2-measure', mode)
            assert page.locator('#dk2-state').is_disabled() == (mode == 'visits_any')
            for k in range(1 if mode == 'visits_any' else len(data['states'])):
                if mode != 'visits_any':
                    page.select_option('#dk2-state', str(k))
                for row in data['records']:
                    if row['step'] != step:
                        continue
                    tiles = page.locator('#dk2-' + row['arm'] + ' span')
                    assert tiles.evaluate_all('''ts => ts.every(tile => {
                        if (!tile.textContent) return true;
                        const light = rgb => {
                            const [r, g, b] = rgb.match(/[0-9]+/g).map(v => v <= 10 ? v/3294.6 : ((v/255+.055)/1.055)**2.4);
                            return .2126*r + .7152*g + .0722*b + .05;
                        };
                        const css = getComputedStyle(tile);
                        const ratio = light(css.color)/light(css.backgroundColor);
                        return Math.max(ratio, 1/ratio) >= 4.5 && tile.scrollWidth <= tile.clientWidth+1;
                    })'''), (row['arm'], i, mode, k)
                    cells = tiles.all_text_contents()
                    values = row[mode] if mode == 'visits_any' else row[mode][k]
                    assert len(cells) == 64
                    for j, value in enumerate(v for line in values for v in line):
                        blocked = data['grid_xy'][j % 8][j // 8][0] == 2 if mode == 'visits_any' else row['value'][k][j//8][j%8] is None
                        if blocked:
                            assert not cells[j]
                        elif mode == 'value':
                            assert abs(float(cells[j])-value) <= .005001
                        else:
                            assert cells[j] == str(value)
    page.select_option('#dk2-measure', 'value')
    page.select_option('#dk2-state', '1')
    for selector, name in [('.dk2-maps', 'maps'), ('.dk2-hook', 'reveal'), ('.prose>table:nth-of-type(2)', 'scores'),
                           ('.dk2-reward', 'reward'), ('.dk2-elevation', 'shaping')]:
        shot(page.locator(selector), name, width)


def routes(page, selector):
    return page.locator(selector).evaluate_all("links=>links.map(a=>a.pathname)")


def check_featured(page):
    button = page.get_by_role('button', name='Filter by featured')
    entries = routes(page, '.entry-link:visible')
    marked = routes(page, '.entry-link:has(.featured)')
    assert DIARY[4] not in entries or DIARY[4] in marked
    if not marked or entries == marked:
        assert not button.is_visible()
        return
    counts = page.locator('.entry-count').all_text_contents()
    button.click()
    assert button.get_attribute('aria-pressed') == 'true'
    assert routes(page, '.entry-link:visible') == marked
    for shelf in page.locator('.shelf:visible').all():
        count = shelf.locator('.entry-link:visible').count()
        assert count and shelf.locator('.entry-count').inner_text() == (
            '1 entry' if count == 1 else f'{count} entries')
    button.press('Space')
    page.mouse.move(0, 0)  # Keep the pointer off entry links when testing their default style.
    assert button.get_attribute('aria-pressed') == 'false'
    assert routes(page, '.entry-link:visible') == entries
    assert page.locator('.entry-count').all_text_contents() == counts


def inspect(browser, base, width):
    errors = []
    page = browser.new_page(viewport={"width":width, "height":844 if width == 390 else 900})
    page.set_default_timeout(9500)
    page.on('pageerror', lambda err: errors.append(str(err)))
    page.on('response', lambda r: errors.append((r.status, r.url)) if r.status >= 400 else None)
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.goto(base + "/notes/", wait_until="commit")
    page.wait_for_url(base + "/")
    page.get_by_role("link", name="About", exact=True).click()
    page.wait_for_url(base + "/about/")
    assert page.locator('.topbar nav [aria-current=page]').inner_text() == "About"
    assert page.locator('main h1').inner_text() == "About"
    assert page.locator('.prose blockquote strong').inner_text() == "coddiwomple"
    parent = {url: slug for slug, entries in SHELVES.items() for url in entries}
    pages = ["/", *SHELVES, "/archive/", "/feed/", *parent]
    shelf_links = {}
    for route in pages:
        page.goto(base + route, wait_until="domcontentloaded")
        page.evaluate("document.fonts.ready")
        assert page.locator('link[rel=canonical]').get_attribute('href') == ORIGIN + route
        assert page.locator('.topbar nav a').all_text_contents() == ['Series', 'About']
        assert routes(page, '.topbar nav a')[-1] == '/about/'
        assert not page.locator('a[href$="/notes/"]').count()
        assert routes(page,'.foot a') == ['/feed/','/archive/']
        assert not page.locator('.archive-banner').count()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), route
        if route == "/" or route in SHELVES:
            assert not page.locator('.prose').count()
            assert page.locator('.reading-list').evaluate_all(
                "lists=>lists.every(ol=>getComputedStyle(ol).listStyleType === 'none')")
            assert page.locator('.entry-link').evaluate_all('''rows=>rows.every(a=>
                getComputedStyle(a).display === 'grid' &&
                [a, ...a.querySelectorAll('*')].every(el=>getComputedStyle(el).textDecorationLine === 'none') &&
                (getComputedStyle(a.querySelector('.entry-arrow')).display === 'none') === (innerWidth < 600)
            )''')
            if route == '/':
                assert page.locator('.colophon').inner_text().startswith('Simply my corner of the web')
                assert page.locator('.colophon a').get_attribute('href') == 'https://apps.apple.com/gb/app/proximity-find-your-line/id6831708339'
                assert SHELVES.keys() <= set(routes(page, '.shelf-head a'))
                for series, entries in SHELVES.items():
                    slug = series.strip('/').split('/')[-1]
                    target = f'.shelf:has(#shelf-{slug}) .entry-link'
                    links = shelf_links[series] = routes(page, target)
                    assert [url for url in links if url in parent] == entries
                    labels = page.locator(target + ' .entry-kicker').all_text_contents()
                    if series == SERIES:
                        expected = ['01', '02', 'Interlude 01', '03', '04', '05']
                    elif entries == MARL:
                        expected = ['01', 'Interlude 01']
                    else:
                        expected = [f'{i+1:02}' for i in range(len(entries))]
                    assert [labels[links.index(url)] for url in entries] == expected
                    assert page.locator(target + ' .entry-summary').count() >= len(entries)
                if width == 1440:
                    assert page.locator('.entry-link').nth(1).evaluate('a=>a.getBoundingClientRect().bottom <= innerHeight')
                name = 'home'
            else:
                assert routes(page, '.entry-link') == shelf_links[route]
                name = 'series' if route == SERIES else route.strip('/').split('/')[-1]
            shot(page, name, width, full_page=True)
            check_featured(page)
        if route == '/archive/':
            assert parent.keys().isdisjoint(routes(page, '.dated-list a'))
            shot(page, 'archive', width, full_page=True)
        page.evaluate('Promise.all(Array.from(document.images, i=>{i.loading="eager";return i.decode()}))')
        if route in parent:
            assert routes(page, '.kicker') == [parent[route]]
            group = shelf_links[parent[route]]
            pos = group.index(route)
            assert routes(page, '.neighbours a') == group[max(0,pos-1):pos] + group[pos+1:pos+2]
        if route == MARL[1]:
            assert routes(page, '.prose a') == [MARL[0]]
            assert page.locator('.prose math').count() == 12
            assert '$' not in page.locator('.prose').text_content()
        if route in DIARY:
            i = DIARY.index(route)
            if i == 0:
                assert DECEPTION[2] in routes(page, '.prose a')
            if i == 1:
                page.wait_for_selector('#dk2-C span')
                page.locator('#dk2-film').evaluate("v=>v.readyState>=1 || new Promise(r=>v.onloadedmetadata=r)")
                shot(page, 'episode-2', width)
                shot(page, 'episode-2-full', width, full_page=True)
            for details in page.locator('.notebook').all():
                details.locator('summary').click()
                assert details.evaluate('d=>d.open')
            if i == 0:
                rocket(page, width)
            if i == 1:
                doorkey(page, width)
        if route == DECEPTION[3]:
            page.click('[data-site="2"]')
            assert page.locator('#explain').inner_text().startswith('After block 2')
            page.click('[data-site="4"]')
            assert page.locator('#explain').inner_text().startswith('After block 4')
        if route == DECEPTION[0]:
            page.check('[name=letter][value=B]')
            assert page.locator('#sender').inner_text() == '15'
            page.check('[name=rule][value=check]')
            assert page.locator('#sender').inner_text() == '5'
        page.evaluate('document.querySelectorAll("details").forEach(d=>d.open=true)')
        page.evaluate('Promise.all(Array.from(document.images, i=>{i.loading="eager";return i.decode()}))')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), route
        if route in DIARY:
            overflow = page.evaluate('''[...document.querySelectorAll(".prose>*,.prose table,#dk2-reveal")]
              .filter(el=>el.clientWidth && el.scrollWidth>el.clientWidth+1 &&
                !(el.matches('table[tabindex="0"]') && getComputedStyle(el).overflowX==='auto'))
              .map(el=>[el.tagName,el.className,el.clientWidth,el.scrollWidth])''')
            assert not overflow, (route, overflow)
        assert not errors, (route, errors)
        print(width, route, "OK", flush=True)
    page.close()


if __name__ == '__main__':
    base = serve()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", args=["--disable-background-networking"])
        for width in (390, 1440):
            inspect(browser, base, width)
        browser.close()
