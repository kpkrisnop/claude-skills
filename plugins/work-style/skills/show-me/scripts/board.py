#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["playwright", "pillow"]
# ///
"""Turn real images into one board that reads at a glance.

usage: board.py board.json OUT.png [--force]

The checks are the point: a board that breaks them is a report in disguise, so
the script refuses it. Fix the content. Do not loosen the limits.
"""
import argparse, base64, html, io, json, pathlib, sys
from PIL import Image
from playwright.sync_api import sync_playwright

MAX_PANELS, TITLE_WORDS, CAPTION_WORDS, LABEL_WORDS = 6, 10, 14, 5
TAGS = {"fix": "#c8402a", "check": "#b87a00", "fixed": "#2f7d4a", "ok": "#2f7d4a", "pick": "#1f5fa8"}
CSS = """*{box-sizing:border-box;margin:0}
body{width:1200px;padding:48px 44px;background:#f6f3ec;color:#1d1c1a;font-family:"Avenir Next","Thonburi",sans-serif}
h1{font-size:54px;line-height:1.08;letter-spacing:-1px;margin-bottom:32px;text-wrap:balance}
main{display:grid;grid-template-columns:repeat(2,1fr);gap:20px}
section{background:#fff;border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
section.wide{grid-column:span 2}
.pics{display:flex;gap:6px;background:#e4dfd3;flex:1}
figure{flex:1;min-width:0;display:flex;flex-direction:column;background:#ece8de}
.fit{position:relative;display:block;width:100%;margin:auto 0;overflow:hidden}.fit img{display:block;width:100%}
svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
figcaption{background:#1d1c1a;color:#fff;font-size:22px;font-weight:600;padding:8px 18px}
.cap{padding:18px 22px 20px;font-size:27px;line-height:1.3;font-weight:600}
.tag{display:inline-block;color:#fff;font-size:20px;font-weight:700;padding:3px 11px;border-radius:6px;margin-right:12px;text-transform:uppercase;vertical-align:3px}
.num{flex:1;display:flex;align-items:center;justify-content:center;font-size:150px;font-weight:700;letter-spacing:-5px;color:#c8402a;padding:30px 0 0;line-height:1}
.src{font-size:18px;color:#6a655c;font-weight:400;margin-top:8px;overflow-wrap:anywhere}"""


def check(b):
    bad = []
    words = lambda s: len(str(s).split())
    ps = b.get("panels", [])
    if not ps:
        bad.append("no panels")
    if len(ps) > MAX_PANELS:
        bad.append(f"{len(ps)} panels, max {MAX_PANELS}: keep what the user must see or decide, or split by topic")
    if words(b["title"]) > TITLE_WORDS:
        bad.append(f"title is {words(b['title'])} words, max {TITLE_WORDS}")
    if sum("number" in p for p in ps) * 2 > len(ps):
        bad.append("more numbers than pictures: this is a text report")
    for n, p in enumerate(ps, 1):
        if words(p.get("caption", "")) > CAPTION_WORDS:
            bad.append(f"panel {n}: caption is {words(p['caption'])} words, max {CAPTION_WORDS}")
        if "number" not in p and not p.get("images"):
            bad.append(f"panel {n}: no image")
        if len(p.get("images", [])) > 3:
            bad.append(f"panel {n}: max 3 images side by side")
        if p.get("tag") and p["tag"] not in TAGS:
            bad.append(f"panel {n}: tag must be one of {', '.join(TAGS)}")
        for i in p.get("images", []):
            if words(i.get("label", "")) > LABEL_WORDS:
                bad.append(f"panel {n}: label over {LABEL_WORDS} words")
            if not pathlib.Path(i["path"]).expanduser().exists():
                bad.append(f"panel {n}: missing file {i['path']}")
    if bad:
        sys.exit("REFUSED\n- " + "\n- ".join(bad))


def figure(i, shown):
    im = Image.open(pathlib.Path(i["path"]).expanduser()).convert("RGB")
    x0, y0, w, h = i.get("crop") or (0, 0, im.width, im.height)
    im = im.crop((x0, y0, x0 + w, y0 + h))
    scale = w / shown  # source pixels per board pixel, keeps marks the same weight
    if w > shown * 2:
        im = im.resize((round(shown * 2), round(h * shown * 2 / w)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    marks = "".join(
        f'<rect x="{x - x0}" y="{y - y0}" width="{mw}" height="{mh}" rx="{8 * scale}" fill="none" stroke="#fff" stroke-width="{10 * scale}"/>'
        f'<rect x="{x - x0}" y="{y - y0}" width="{mw}" height="{mh}" rx="{8 * scale}" fill="none" stroke="#e0301e" stroke-width="{5 * scale}"/>'
        for x, y, mw, mh in i.get("marks", []))
    label = f'<figcaption>{html.escape(i["label"])}</figcaption>' if i.get("label") else ""
    data = base64.b64encode(buf.getvalue()).decode()
    return (f'<figure>{label}<div class="fit"><img src="data:image/png;base64,{data}">'
            f'<svg viewBox="0 0 {w} {h}">{marks}</svg></div></figure>')


def panel(p):
    e = html.escape
    wide = p.get("wide", False)
    if "number" in p:
        top = f'<div class="num">{e(str(p["number"]))}</div>'
    else:
        shown = (1112 if wide else 546) / len(p["images"])
        top = '<div class="pics">' + "".join(figure(i, shown) for i in p["images"]) + "</div>"
    tag = f'<span class="tag" style="background:{TAGS[p["tag"]]}">{p["tag"]}</span>' if p.get("tag") else ""
    src = f'<div class="src">{e(p["source"])}</div>' if p.get("source") else ""
    return (f'<section class="{"wide" if wide else ""}">{top}'
            f'<div class="cap">{tag}{e(p.get("caption", ""))}{src}</div></section>')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("board")
    ap.add_argument("out")
    ap.add_argument("--force", action="store_true", help="overwrite an existing output")
    a = ap.parse_args()
    b = json.loads(pathlib.Path(a.board).read_text())
    check(b)
    out = pathlib.Path(a.out).expanduser().resolve()
    if out.exists() and not a.force:
        sys.exit(f"already exists, pick a new name or pass --force: {out}")
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = (f"<!doctype html><meta charset=utf-8><style>{CSS}</style><h1>{html.escape(b['title'])}</h1>"
           f"<main>{''.join(panel(p) for p in b['panels'])}</main>")
    with sync_playwright() as p:
        br = p.chromium.launch(channel="chrome")
        page = br.new_page(viewport={"width": 1200, "height": 400}, device_scale_factor=2)
        page.set_content(doc, wait_until="load")
        page.screenshot(path=out, full_page=True)
        br.close()
    print(out)


main()
