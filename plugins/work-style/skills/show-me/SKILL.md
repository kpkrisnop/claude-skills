---
name: show-me
description: Report to the user with pictures instead of text. Use at the END of any task that built, fixed, designed, audited, compared or researched something, before writing the final reply, so the proof is a screenshot, render, before/after or highlighted web page and the chat is three lines. Also use when the user says "show me", "prove it", "proof", "open the screenshot", "make an infographic", "image presentation", "don't verbose", "too long", "less text", or "I can't read this". Not for quick factual answers, casual chat or a one-line change.
---

# Show me

The user does not read end-of-task reports and does not trust a text summary as proof. Show the real thing, then stop.

## The reply

At most three short lines, about 40 words:

1. What came of it.
2. What is open on screen.
3. What the user must decide or do, if anything.

No table, no list of steps taken, no file list, no recap. This holds even when the work was long.

Two things always go in the text, however short it is: anything that **failed or was not checked**, and anything **irreversible or unsafe**. Never let a nice picture hide them. If a visible result has no picture, write "No screenshot yet".

## Pick the lightest proof

Take the first one that works:

1. **Open the real thing.** The app, page, CAD file, PDF or video itself.
2. **One raw screenshot or render**, cropped to the part that matters.
3. **Before and after**, same crop, side by side.
4. **A board** (below), when there are 2 to 6 separate things to see.
5. **A video or simulation**, when the point is motion.
6. **An interactive page**, when the user has to choose, tick or tune something.

Open it with `open <file>`. A path alone is not showing. Look at every image yourself first: wrong crop, unreadable text, blank areas.

## Research: screenshot the source

Each claim that matters gets a capture of the page that says it, with the sentence highlighted:

```bash
~/.claude/skills/show-me/scripts/shot.py "<url>" out.png --find "exact words on the page"
```

- It stamps the URL and date under the image.
- **Exit 3 means the words are not on that page.** The claim is unproven: find another source or tell the user. Do not swap in a looser quote that does not support the claim.
- `--selector CSS` captures one element. `--full` captures the whole page.
- When the proof is one row of a table, capture the whole table with `--selector` and put a `marks` box on the row, so its header stays visible.
- If the user asked you to look something up, it is research, even when the answer is one word.
- For a page behind a login, use Claude in Chrome. For a CAPTCHA or a block, use another source.

## Board

```bash
~/.claude/skills/show-me/scripts/board.py board.json out.png
```

Format: `examples/board.json`. `crop` and `marks` are `[x, y, width, height]` in pixels of the source image. `tag` is `fix` (still broken), `fixed`, `check` (the user must look), `ok` or `pick`.

The script refuses more than 6 panels, long captions, and panels without an image. Cut the content to fit. Never get around it by making a picture of text.

What makes a board readable:

- **A table is not a visual**, even when it is rendered as an image. Neither is a status list or boxes of text.
- **Show only what the user must see or decide.** Passed checks get no panel. "0.3 mm clearance, OK" is noise.
- **Zoom in until the problem is obvious.** Crop to it and put one red box on it. Do not number pins on a full view and explain them in a side list: the eye has to jump back and forth.
- **Say what it means, not the spec.** "Label says 1500uF, parts list says 470uF", not "C1 silk/BOM mismatch".
- **One fact, one place.** Do not repeat a caption in the chat.
- **Real images only.** Screenshots, renders, photos, plots of real data. Never draw a fake screen or invent a number. Mark an estimate as one.

For charts, plot the real data and put the plot in a panel.

## Where files go

Proof images go in the scratchpad. Save to the project folder only when the user will need the image again, or asks. Everything stays on this Mac: publishing or sending it needs the user's yes.
