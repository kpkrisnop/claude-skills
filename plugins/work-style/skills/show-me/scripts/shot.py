#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright", "pillow"]
# ///
"""Screenshot a web page as evidence, with the proving sentence highlighted.

usage: shot.py URL OUT.png [--find "exact words on the page"] [--selector CSS] [--full] [--width 1000]

--find highlights the first visible match and crops around it. Exit 3 means the
words are not on the page, so the claim is not proven by that page.
The URL and capture date are stamped under the image.
"""
import argparse, datetime, pathlib, sys
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

FIND = """(want) => {
  const norm = s => s.replace(/[\\u2018\\u2019]/g, "'").replace(/[\\u201c\\u201d]/g, '"').replace(/\\s/g, ' ').toLowerCase();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let text = '', map = [], n;
  while (n = walk.nextNode()) {
    const p = n.parentElement;
    if (!p || p.closest('script,style,noscript,template') || !p.getClientRects().length) continue;
    const s = norm(n.data);
    for (let i = 0; i < s.length; i++) {
      if (s[i] === ' ' && text.endsWith(' ')) continue;
      text += s[i]; map.push([n, i]);
    }
  }
  const w = norm(want).replace(/ +/g, ' ').trim();
  for (let at = text.indexOf(w); at >= 0; at = text.indexOf(w, at + 1)) {
    const r = document.createRange();
    r.setStart(...map[at]);
    const [en, ei] = map[at + w.length - 1];
    r.setEnd(en, ei + 1);
    const rects = [...r.getClientRects()].filter(b => b.width > 1 && b.height > 1);
    if (!rects.length) continue;
    const out = rects.map(b => [b.x + scrollX, b.y + scrollY, b.width, b.height]);
    for (const [x, y, wd, h] of out) {
      const d = document.createElement('div');
      d.style.cssText = `position:absolute;left:${x - 3}px;top:${y - 2}px;width:${wd + 6}px;height:${h + 4}px;background:#ffd400;opacity:.45;z-index:2147483647;pointer-events:none;mix-blend-mode:multiply`;
      document.documentElement.append(d);
    }
    return out;
  }
  return null;
}"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out")
    ap.add_argument("--find")
    ap.add_argument("--selector")
    ap.add_argument("--full", action="store_true")
    ap.add_argument("--width", type=int, default=1000)
    ap.add_argument("--height", type=int, default=700)
    a = ap.parse_args()
    out = pathlib.Path(a.out).expanduser().resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome")
        page = b.new_page(viewport={"width": a.width, "height": a.height}, device_scale_factor=2)
        r = page.goto(a.url, wait_until="load", timeout=45000)
        page.wait_for_timeout(1500)
        if r and r.status >= 400:
            sys.exit(f"HTTP {r.status}: not evidence")
        if a.find:
            rects = page.evaluate(FIND, a.find)
            if not rects:
                print("NOT FOUND on the page: " + a.find, file=sys.stderr)
                sys.exit(3)
            top = min(x[1] for x in rects)
            bottom = max(x[1] + x[3] for x in rects)
            total = page.evaluate("document.documentElement.scrollHeight")
            y = max(0, top - 170)
            h = min(max(bottom - top + 340, 380), 1400, total - y)
            page.screenshot(path=out, full_page=True, clip={"x": 0, "y": y, "width": a.width, "height": h})
        elif a.selector:
            page.locator(a.selector).first.screenshot(path=out)
        else:
            page.screenshot(path=out, full_page=a.full)
        final = page.url
        b.close()
    im = Image.open(out).convert("RGB")
    bar = Image.new("RGB", (im.width, im.height + 52), "#1d1c1a")
    bar.paste(im, (0, 0))
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    stamp = f"{final[:110]}   ·   {datetime.date.today():%d %b %Y}"
    ImageDraw.Draw(bar).text((20, im.height + 12), stamp, fill="#f6f3ec", font=font)
    bar.save(out)
    print(out)


main()
