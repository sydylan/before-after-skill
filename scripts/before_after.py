#!/usr/bin/env python3
"""One before-and-after picture with red circles. `find` lists what differs; `make` draws it."""
import argparse, os, sys
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont
except ImportError:
    sys.exit("Needs Pillow: python3 -m pip install pillow")

RED, GREEN, CIRCLE = "#B42318", "#067647", "#F04438"
PAD, HEAD, GAP = 20, 56, 30


def box(text):
    try:
        x, y, w, h = (int(float(v)) for v in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' should be x,y,w,h")
    if w <= 0 or h <= 0:
        raise argparse.ArgumentTypeError(f"'{text}' needs a width and height above 0")
    return x, y, w, h


def font(size):
    for p in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "C:/Windows/Fonts/arialbd.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    try:
        return ImageFont.load_default(size)
    except TypeError:  # Pillow before 10.1
        return ImageFont.load_default()


def load(path):
    if not os.path.exists(path):
        sys.exit(f"No such picture: {path}")
    return Image.open(path).convert("RGB")


def find(a):
    b, c = load(a.before), load(a.after)
    if b.size != c.size:
        print(f"Sizes differ: before {b.size}, after {c.size}. Retake them at one window size.")
    w, h = min(b.width, c.width), min(b.height, c.height)
    d = ImageChops.difference(b.crop((0, 0, w, h)), c.crop((0, 0, w, h))).convert("L").point(lambda v: 255 if v > 30 else 0)
    n = 16  # cells this size, joined when they touch
    cells = {(x, y) for y in range(0, h, n) for x in range(0, w, n) if d.crop((x, y, min(x + n, w), min(y + n, h))).getbbox()}
    areas = []
    while cells:
        todo, seen = [cells.pop()], []
        while todo:
            x, y = todo.pop()
            seen.append((x, y))
            for dx in (-2 * n, -n, 0, n, 2 * n):
                for dy in (-n, 0, n):
                    if (x + dx, y + dy) in cells:
                        cells.remove((x + dx, y + dy))
                        todo.append((x + dx, y + dy))
        x0, y0 = min(p[0] for p in seen), min(p[1] for p in seen)
        x1, y1 = max(p[0] for p in seen) + n, max(p[1] for p in seen) + n
        t = d.crop((x0, y0, min(x1, w), min(y1, h))).getbbox()
        areas.append((x0 + t[0], y0 + t[1], t[2] - t[0], t[3] - t[1]))
    if not areas:
        print("The two pictures are the same.")
        return
    for r in sorted(areas, key=lambda r: -r[2] * r[3])[:20]:
        print(",".join(map(str, r)))
    if len(areas) > 20:
        print(f"...and {len(areas) - 20} smaller ones")
    if max(r[2] * r[3] for r in areas) > 0.4 * w * h:
        print("A large area moved. Something shifted the page: line them up with --crop and --crop-after.")


def half(im, crop, circles, zoom, name):
    x, y, w, h = crop or (0, 0, im.width, im.height)
    if x < 0 or y < 0 or x + w > im.width or y + h > im.height:
        sys.exit(f"The {name} crop {x},{y},{w},{h} runs outside the picture ({im.width}x{im.height}).")
    out = im.crop((x, y, x + w, y + h)).resize((round(w * zoom), round(h * zoom)), Image.LANCZOS)
    d = ImageDraw.Draw(out)
    for cx, cy, cw, ch in circles:
        if cx + cw <= x or cy + ch <= y or cx >= x + w or cy >= y + h:
            sys.exit(f"The {name} circle {cx},{cy},{cw},{ch} is outside the crop, so nobody would see it.")
        # An ellipse through a box's corners clears the words in it; short wide boxes get a rounded box.
        x0, y0, x1, y1 = ((cx - x) * zoom, (cy - y) * zoom, (cx + cw - x) * zoom, (cy + ch - y) * zoom)
        if cw > 5 * ch:
            m = 10
            d.rounded_rectangle((max(2, x0 - m), max(2, y0 - m), min(out.width - 3, x1 + m), min(out.height - 3, y1 + m)), radius=22, outline=CIRCLE, width=4)
        else:
            mx, my = (x1 - x0) * 0.21 + 4, (y1 - y0) * 0.21 + 4
            d.ellipse((max(2, x0 - mx), max(2, y0 - my), min(out.width - 3, x1 + mx), min(out.height - 3, y1 + my)), outline=CIRCLE, width=4)
    return out


def make(a):
    both = a.circle or []
    cb, ca = both + (a.circle_before or []), both + (a.circle_after or [])
    if not cb and not ca:
        sys.exit("Nothing is circled. Add --circle x,y,w,h (run `find` to see what differs).")
    if max(len(cb), len(ca)) > 5:
        print("More than five circles is hard to read. Consider a tighter crop.")
    b = half(load(a.before), a.crop, cb, a.zoom, "before")
    c = half(load(a.after), a.crop_after or a.crop, ca, a.zoom, "after")
    wide = b.width + c.width + GAP + 2 * PAD
    side = not a.stack and (wide <= 1300 or (wide <= 1700 and b.width < 1.9 * b.height))
    side = a.side or side
    W = b.width + c.width + GAP + 2 * PAD if side else max(b.width, c.width) + 2 * PAD
    H = HEAD + max(b.height, c.height) + PAD if side else 2 * HEAD + b.height + c.height + 2 * PAD
    s = Image.new("RGB", (W, H), "white")
    d, f = ImageDraw.Draw(s), font(28)
    x2, y2 = (PAD + b.width + GAP, 0) if side else (PAD, HEAD + b.height + PAD)
    d.text((PAD, 14), a.before_label, font=f, fill=RED)
    s.paste(b, (PAD, HEAD))
    d.text((x2, y2 + 14), a.after_label, font=f, fill=GREEN)
    s.paste(c, (x2, y2 + HEAD))
    s.save(a.out)
    print(f"Saved {a.out} ({W}x{H}). Open it and check the circles before sending.")


p = argparse.ArgumentParser(description=__doc__)
sub = p.add_subparsers(dest="cmd", required=True)
q = sub.add_parser("find")
q.add_argument("before"); q.add_argument("after"); q.set_defaults(run=find)
q = sub.add_parser("make")
q.add_argument("before"); q.add_argument("after"); q.add_argument("--out", required=True)
for o in ("--crop", "--crop-after"):
    q.add_argument(o, type=box)
for o in ("--circle", "--circle-before", "--circle-after"):
    q.add_argument(o, type=box, action="append")
q.add_argument("--zoom", type=float, default=1)
g = q.add_mutually_exclusive_group(); g.add_argument("--stack", action="store_true"); g.add_argument("--side", action="store_true")
q.add_argument("--before-label", default="Before"); q.add_argument("--after-label", default="After")
q.set_defaults(run=make)
a = p.parse_args(); a.run(a)
