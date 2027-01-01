#!/usr/bin/env python3
"""Paint the cockpit's original ink-wash scenes (needs numpy + pillow; run by hand, output is committed).

  python3 tools/art/inkwash.py shell/worlds/ink [scene ...]   (frost.png belongs in shell/assets/scenes)

Per scene: <name>.jpg (wallpaper), <name>-d.jpg (parallax and line drawing), <name>-glass.jpg (blurred, for panels).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2000, 1250
SCENES = {
    # sky top, sky low, mist, moon, near ink, landmark, snow
    "shinobi": dict(top="#090807", low="#2a1712", mist="#5a3227", moon="#c8321f", ink="#080606", mark="pagoda", snow=0, seed=7),
    "system": dict(top="#04070c", low="#0c2234", mist="#1f5674", moon="#4cc3ff", ink="#03060a", mark="spires", snow=0, seed=21),
    "realm": dict(top="#0b0f14", low="#33404b", mist="#8799a6", moon="#e6edf0", ink="#090c10", mark="keep", snow=700, seed=35),
    # the same three places by day: ink on washi
    "shinobi-light": dict(top="#e6d8bd", low="#f6ead2", mist="#e8cdb0", moon="#cf3a24", ink="#3a2a22", mark="pagoda", snow=0, seed=7),
    "system-light": dict(top="#c9dbe4", low="#eef4f2", mist="#bcd5df", moon="#2f7fa8", ink="#22333f", mark="spires", snow=0, seed=21),
    "realm-light": dict(top="#cfd6da", low="#f1f1ec", mist="#d5dcdf", moon="#fffdf6", ink="#39434b", mark="keep", snow=700, seed=35),
}


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise1(rng, n, first, octaves, rough=0.52):
    """Fractal 1-D noise in about -1..1."""
    out, amp, total = np.zeros(n), 1.0, 0.0
    for o in range(octaves):
        k = first * 2 ** o + 2
        out += amp * np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.uniform(-1, 1, k))
        total += amp
        amp *= rough
    return out / total


def noise2(rng, first, octaves, stretch=1):
    """Fractal 2-D noise in 0..1; stretch > 1 gives horizontal wisps."""
    out, amp, total = np.zeros((H, W)), 1.0, 0.0
    for o in range(octaves):
        kx, ky = max(2, first * 2 ** o // stretch), max(2, first * 2 ** o)
        img = Image.fromarray(rng.uniform(0, 1, (ky, kx)).astype(np.float32))
        out += amp * np.asarray(img.resize((W, H), Image.BICUBIC))
        total += amp
        amp *= 0.55
    out /= total
    return np.clip((out - out.min()) / (out.max() - out.min()), 0, 1)


def pine(d, x, y, h, rng):
    d.line([(x, y), (x, y - h)], fill=255, width=max(2, int(h / 36)))
    for i in range(9):
        t = i / 9
        w, yy = h * 0.27 * (1 - t) * rng.uniform(0.75, 1.2), y - h * (0.16 + 0.82 * t)
        d.polygon([(x - w, yy + h * .05), (x + w, yy + h * .05), (x + w * .15, yy - h * .09), (x - w * .15, yy - h * .09)], fill=255)


def pagoda(d, x, y, s):
    for i in range(5):
        w, yy = s * (1 - i * 0.13), y - i * s * 0.40
        d.rectangle([x - w * .30, yy - s * .32, x + w * .30, yy], fill=255)
        ey = yy - s * .30
        d.polygon([(x - w * .66, ey - s * .05), (x - w * .52, ey + s * .03), (x + w * .52, ey + s * .03), (x + w * .66, ey - s * .05),
                   (x + w * .30, ey - s * .13), (x - w * .30, ey - s * .13)], fill=255)
    top = y - 5 * s * .40
    d.line([(x, top + s * .1), (x, top - s * .42)], fill=255, width=max(2, int(s / 22)))
    for r in range(4):
        d.line([(x - s * .06, top - s * (.02 + r * .07)), (x + s * .06, top - s * (.02 + r * .07))], fill=255, width=2)


def spires(d, x, y, s):
    for dx, h, w in ((-1.5, 1.1, .2), (-.9, 1.9, .26), (-.25, 3.0, .34), (.45, 2.2, .28), (1.1, 1.3, .22)):
        cx = x + dx * s
        d.polygon([(cx - w * s, y), (cx - w * s * .55, y - h * s * .7), (cx, y - h * s), (cx + w * s * .55, y - h * s * .7), (cx + w * s, y)], fill=255)


def keep(d, x, y, s):
    d.rectangle([x - s * 1.7, y - s * .55, x + s * 1.7, y], fill=255)
    for dx, h, w in ((-1.6, 1.15, .26), (-.6, 1.7, .3), (.25, 2.3, .34), (1.45, 1.3, .27)):
        cx, top = x + dx * s, y - h * s
        d.rectangle([cx - w * s, top, cx + w * s, y], fill=255)
        for k in range(4):
            bx = cx - w * s * 1.15 + k * w * s * .66
            d.rectangle([bx, top - s * .12, bx + w * s * .36, top + s * .06], fill=255)
    for k in range(17):
        bx = x - s * 1.7 + k * s * .2
        d.rectangle([bx, y - s * .64, bx + s * .11, y - s * .5], fill=255)


def raven(d, x, y, s):
    d.line([(x - s, y - s * .35), (x - s * .4, y - s * .5), (x, y), (x + s * .45, y - s * .55), (x + s, y - s * .3)], fill=255, width=max(2, int(s / 6)), joint="curve")


def paint(c):
    rng = np.random.default_rng(c["seed"])
    yy, xx = np.mgrid[0:H, 0:W].astype(float)
    day = 1 if rgb(c["low"]).mean() > 128 else 0
    top, low, mist, moon, ink = (rgb(c[k]) for k in ("top", "low", "mist", "moon", "ink"))

    def over(a, color):   # blend a flat colour in by mask 0..1
        nonlocal img
        img = img * (1 - a[..., None]) + color * a[..., None]

    t = np.clip(yy / (H * .72), 0, 1)[..., None] ** 1.5
    img = top * (1 - t) + low * t
    wash = noise2(rng, 3, 6)
    img *= ((0.72 + 0.56 * wash) if day == 0 else (.93 + .1 * wash))[..., None]

    # Moon: halo, disc with ink mottling, then thin cloud bands drifting across it.
    mx, my, r = W * .735, H * .33, 205
    dist = np.hypot(xx - mx, yy - my)
    over(np.exp(-np.maximum(dist - r, 0) / 230) * .34, moon)
    over(np.exp(-np.maximum(dist - r, 0) / 40) * .22, moon)
    disc = np.clip((r - dist) / 1.6, 0, 1)
    over(disc, moon * 1.0)
    mott = noise2(rng, 9, 5)
    over(disc * np.clip(mott - .5, 0, 1) * .75, moon * .45)
    wisps = np.clip(noise2(rng, 14, 5, stretch=7) - .56, 0, 1) * 2.6
    over(np.clip(wisps * np.exp(-((yy - my - 50) / 150) ** 2), 0, .85), low * .75)

    depth = np.full((H, W), 20.0)
    depth[dist < r] = 34

    # Ridges, far to near: each darker and closer, with mist pooling at its foot.
    layers = [(.60, 150, 3, .86), (.665, 130, 4, .66), (.735, 120, 5, .44), (.82, 105, 6, .20), (.93, 80, 7, 0)]
    for i, (base, amp, first, far) in enumerate(layers):
        ridge = noise1(rng, W, first, 9)
        if i == 0:   # one great peak off-centre, left of the moon
            ridge = ridge * .55 + 1.95 * np.exp(-np.abs((np.arange(W) - W * .40) / 250.) ** 1.25) + .55 * np.exp(-((np.arange(W) - W * .58) / 150.) ** 2)
        line = H * base - ridge * amp
        mask = Image.fromarray((np.clip(yy - line + .5, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(mask)
        if i == 3:
            px = int(W * .20)
            {"pagoda": pagoda, "spires": spires, "keep": keep}[c["mark"]](d, px, line[px] + 16, 104)
            for x in rng.integers(40, W - 40, 34):
                if abs(x - px) > 170:
                    pine(d, int(x), line[x] + 8, rng.uniform(34, 74), rng)
        if i == 4:
            for x in np.concatenate([rng.integers(0, int(W * .17), 9), rng.integers(int(W * .80), W, 12)]):
                pine(d, int(x), line[x] + 12, rng.uniform(120, 250), rng)
        m = np.asarray(mask, float) / 255
        body = ink * (1 - far) + (low * .55 + mist * .45) * far * .8
        rock = noise2(rng, 26, 4, stretch=3)
        shade = np.clip((yy - line[None, :]) / 210, 0, 1)
        colour = body * (0.82 + .36 * rock)[..., None]
        fog = (shade ** 1.3 * (.62 * far + .10) * (0.55 + .9 * noise2(rng, 5, 4, stretch=4)))[..., None]
        colour = colour * (1 - fog) + mist * fog
        rim = np.clip(1 - np.abs(yy - line[None, :]) / 5, 0, 1) * np.exp(-np.abs(xx - mx) / 420) * (.30 + .3 * far)
        colour = colour * (1 - rim[..., None]) + moon * rim[..., None]
        img = img * (1 - m[..., None]) + colour * m[..., None]
        depth = depth * (1 - m) + (60 + i * 46) * m

    birds = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(birds)
    for bx, by, s in ((-330, -70, 17), (-285, -100, 12), (-245, -58, 14), (-60, -38, 19), (35, 14, 13)):
        raven(d, mx + bx, my + by, s)
    over(np.asarray(birds, float) / 255 * .92, ink)

    if c["snow"]:
        flakes = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(flakes)
        for x, y, s, a in zip(rng.uniform(0, W, c["snow"]), rng.uniform(0, H, c["snow"]), rng.gamma(1.6, 1.0, c["snow"]), rng.uniform(60, 200, c["snow"])):
            d.ellipse([x, y, x + s, y + s], fill=int(a))
        over(np.asarray(flakes.filter(ImageFilter.GaussianBlur(.7)), float) / 255 * .8, np.array([235., 242., 246.]))

    # Washi grain and a vignette that keeps bar and corners readable.
    img += (rng.normal(0, 1, (H, W)) * 2.2 + (noise2(rng, 160, 3, stretch=5) - .5) * 9)[..., None]
    v = np.hypot((xx - W / 2) / (W * .62), (yy - H / 2) / (H * .66))
    img *= (1 - (.12 if day else .42) * np.clip(v - .45, 0, 1) ** 1.4)[..., None]
    if not day:
        img *= (.62 + .38 * np.clip(yy / 90, 0, 1))[..., None]
    pic = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    return pic, Image.fromarray(np.clip(depth, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))


def frost():
    """Frost for Night watch: needles growing in from the edges, as an alpha mask (half size)."""
    rng = np.random.default_rng(3)
    w, h = 960, 600
    im = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(im)

    def needle(x, y, a, length, depth):
        x2, y2 = x + np.cos(a) * length, y + np.sin(a) * length
        d.line([(x, y), (x2, y2)], fill=int(60 + 45 * depth), width=1)
        if depth == 0:
            return
        for k in range(1, 10):
            t = k / 10
            for side in (-1, 1):
                needle(x + (x2 - x) * t, y + (y2 - y) * t, a + side * .95, length * .46 * (1 - t), depth - 1)

    for _ in range(230):
        p, edge = rng.uniform(), rng.integers(4)
        x, y, a = ((p * w, 0, np.pi / 2), (p * w, h, -np.pi / 2), (0, p * h, 0), (w, p * h, np.pi))[edge]
        corner = abs(p - .5) * 2
        needle(x, y, a + rng.normal(0, .45), 14 + 120 * corner ** 3 * rng.uniform(.5, 1), 2)
    yy, xx = np.mgrid[0:h, 0:w]
    e = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(float)
    haze = np.exp(-e / 13) * 95
    a = np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(.5)), float) * np.exp(-e / 90) + haze, 0, 255).astype(np.uint8)
    out = Image.new("LA", (w, h), 255)
    out.putalpha(Image.fromarray(a))
    return out


def main():
    out = Path(sys.argv[1])
    for name, c in SCENES.items():
        if len(sys.argv) > 2 and name not in sys.argv[2:]:
            continue
        pic, depth = paint(c)
        pic.save(out / f"{name}.jpg", quality=84, optimize=True, progressive=True)
        # one file for both: red = nearness, green = the picture as a line drawing
        g = np.asarray(pic.convert("L").filter(ImageFilter.GaussianBlur(1.6)), float)
        gy, gx = np.gradient(g)
        e = np.hypot(gx, gy)
        e = np.clip(e / np.percentile(e, 99) * 255, 0, 255).astype(np.uint8)
        near = np.asarray(depth.convert("L").resize(pic.size))
        Image.fromarray(np.dstack([near, e, near])).save(out / f"{name}-d.jpg", quality=80)
        pic.resize((480, 300)).filter(ImageFilter.GaussianBlur(9)).save(out / f"{name}-glass.jpg", quality=80)
    if len(sys.argv) < 3:
        frost().save(out / "frost.png", optimize=True)


if __name__ == "__main__":
    main()
