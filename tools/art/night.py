#!/usr/bin/env python3
"""Paint the other half of the day for a world's wallpapers (needs numpy, scipy, pillow; run by hand).

  python3 tools/art/night.py <worlds folder> [name ...]

Reads <name>.jpg and <name>-d.jpg (red = nearness: the character) and writes <name>-dark.* or <name>-light.*.
Paper drawings become glowing lines on night; the character stays itself, lit by the scene's own light."""
import concurrent.futures
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import gaussian_filter as blur

W, H = 1920, 1200
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
LUM = np.array([.2126, .7152, .0722], np.float32)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)


def step(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def on(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def light(img, colour, amount):   # screen: adds light and never clips hard
    return 1 - (1 - np.clip(img, 0, 1)) * (1 - np.clip(rgb(colour) * amount[..., None], 0, 1))


def spot(x, y, r):
    return np.exp(-np.hypot(XX - x * W, YY - y * H) / (r * W))


def parts(img):
    g = img @ LUM
    sat = img.max(-1) - img.min(-1)
    return g, sat


def dots(seed, n, big, soft=.7):
    rng = np.random.default_rng(seed)
    out = np.zeros((H, W), np.float32)
    for x, y, s, a in zip(rng.integers(0, W, n), rng.integers(0, H, n), rng.gamma(1.5, big, n), rng.uniform(.35, 1, n)):
        r = int(s * 2) + 2
        ys, xs = slice(max(0, y - r), y + r), slice(max(0, x - r), x + r)
        out[ys, xs] = np.maximum(out[ys, xs], a * np.clip(s - np.hypot(XX[ys, xs] - x, YY[ys, xs] - y) + .5, 0, 1))
    return blur(out, soft)


def clouds(seed, size=140):
    n = sum(blur(np.random.default_rng(seed + i).standard_normal((H, W)).astype(np.float32), (size / 2 ** i, size * 2.4 / 2 ** i)) * size / 2 ** i for i in range(4))
    return (n - n.min()) / (n.max() - n.min())


def blueprint(img, near, ground, deep, line, keep=.75, bright=.8):
    """White paper with a drawing on it -> the same drawing glowing in the dark."""
    g, sat = parts(img)
    ink = np.clip(1 - g, 0, 1) ** .8
    glow = blur(ink * (1 - near), 9) * .5 + blur(ink * (1 - near), 36) * .35
    away = np.clip(np.hypot((XX - W / 2) / W, (YY - H / 2) / H) * 1.5, 0, 1)
    back = on(np.broadcast_to(rgb(ground), img.shape), rgb(deep), away)
    back = light(back, line, ink * bright)
    back = light(back, line, glow * bright * .7)
    return on(back, np.clip(img * 1.05, 0, 1), step(sat, .22, .5) * keep)   # coloured strokes keep their colour


def figure(img, near, dim, tint, gamma=1.25, down=.42):
    """The character by night: whites down, colours kept, a cool or warm cast in the shadows."""
    g, sat = parts(img)
    whites = step(g, .55, 1) * (1 - step(sat, .1, .45))
    lit = np.clip(img, 0, 1) ** gamma * dim
    lit = lit * (1 - down * whites[..., None])
    return on(lit, lit * .55 + rgb(tint) * (lit @ LUM)[..., None] * 1.1, 1 - step(sat, .1, .4))


def rim(near, dx, dy, wide=14):
    """A thin light along the side of the character that faces (dx, dy)."""
    b = blur(near, wide / 3)
    gy, gx = np.gradient(b)
    return np.clip(-(gx * dx + gy * dy) * wide * 1.4, 0, 1) * near


def tony(i, n):
    x = on(blueprint(i, n, "#071426", "#02060f", "#62cfff"), figure(i, n, .84, "#8fc4ff"), step(n, .25, .75))
    x = light(x, "#59c8ff", rim(n, -1, -.4) * .55)
    core = spot(.655, .915, .05)
    return light(light(x, "#ffe2a0", core * .55), "#ff9a4a", spot(.655, .915, .17) * .2)


def comic(i, n):
    g, _ = parts(i)
    page = on(np.broadcast_to(rgb("#0b0507"), i.shape), rgb("#a5262a"), np.clip(1 - g, 0, 1) ** 1.3 * .62)
    page = page * (.45 + .75 * np.exp(-np.hypot((XX - W * .45) / W, (YY - H * .7) / H) * 1.9))[..., None]
    x = on(page, figure(i, n, .95, "#ffb0a0", 1.12), step(n, .3, .7))
    return light(light(x, "#cfeaff", spot(.408, .81, .035) * .7), "#6fc6ff", spot(.408, .81, .13) * .4)


def loki(i, n):
    x = on(blueprint(i, n, "#06180f", "#010604", "#c79a3a", .35, .5), figure(i, n, .86, "#a8e6c0"), step(n, .3, .8))
    return light(light(x, "#46f0a0", rim(n, -1, -.2) * .45), "#2fd086", spot(.42, .45, .2) * .14)


def spider(i, n):
    eyes = np.maximum(step(spot(.285, .5, .1), .35, .6), step(spot(.17, .6, .05), .3, .6))   # the white between the drawn limbs is paper too, the eyes aren't
    man = on(figure(i, n, .82, "#7f98e8", down=.84), figure(i, n, .95, "#dfe8ff", 1, 0), eyes)
    x = on(blueprint(i, n, "#0a0f2c", "#03040f", "#ff5c78", bright=.7), man, step(n, .3, .75))
    return light(x, "#5a8cff", rim(n, -.4, 1) * .5)


def temple(i, n):
    g, sat = parts(i)
    red = step(sat, .25, .55)
    sky = on(np.broadcast_to(rgb("#101a30"), i.shape), rgb("#05070e"), np.clip(1 - YY / H * 1.25, 0, 1))
    r = np.hypot(XX - W * .765, YY - H * .24)
    air = step(g, .35, .95)
    disc = np.clip(118 - r + .5, 0, 1)
    sky = light(sky, "#9db6e8", np.exp(-np.maximum(r - 118, 0) / 150) * .5)
    sky = on(sky, rgb("#f3ead6") * (.86 + .14 * clouds(5, 40))[..., None], disc)
    x = sky * (.10 + .92 * air)[..., None]                       # ink stays black, mist takes the moonlight
    x = light(x, "#5f7fb8", air * step(YY / H, .5, 1) * .28)
    x = on(x, np.clip(i, 0, 1) ** 1.15 * .95, red)
    return light(light(x, "#ff3a22", blur(red, 26) * .34), "#ffb04a", spot(.327, .77, .035) * .3)


def snow(i, n):
    g, _ = parts(i)
    back = on(np.broadcast_to(rgb("#18304c"), i.shape), rgb("#050a14"), np.clip(1 - YY / H * 1.1, 0, 1))
    band = np.exp(-((YY / H - .2 - .1 * np.sin(XX / W * 5) - .05 * np.sin(XX / W * 13 + 1)) / .13) ** 2)
    back = light(back, "#3fe0b0", band * clouds(8, 60) * .75)      # northern lights
    back = light(back, "#7a6cff", np.roll(band, -90, 0) * clouds(9, 60) * .4)
    back = light(back, "#ffffff", dots(3, 260, .7, .5) * step(1 - YY / H, .45, .9) * .7)
    cold = np.clip(i, 0, 1) ** 1.7 * (rgb("#8fb4e0") * .82)
    x = on(back, cold, step(n, .25, .75))
    x = light(x, "#6fe6c8", rim(n, 0, -1, 22) * .4)
    return light(x, "#eaf4ff", dots(12, 420, 1.7) * .85)


def battle(i, n):
    g, _ = parts(i)
    x = np.clip(i, 0, 1) ** 1.75 * rgb("#7f9ac8") * .85
    fire = clouds(4, 170)
    glow = np.exp(-YY / (H * .42)) * (.35 + .9 * fire)
    x = light(x, "#ff6a1e", glow * (1 - n) * .55)
    x = light(x, "#ff9a3c", rim(n, -.5, -1, 18) * .75)
    x = light(x, "#ffb057", (g ** 2.2) * (1 - n) * np.exp(-YY / (H * .7)) * .4)
    return light(x, "#ffb45a", dots(6, 230, 1.3, .9) * .95)


def wanted(i, n):
    x = np.clip(i, 0, 1) ** 1.5
    pool = np.exp(-(((XX - W * .55) / (W * .36)) ** 2 + ((YY - H * .56) / (H * .5)) ** 2))
    x = x * (rgb("#ffcf90") * (.13 + 1.0 * pool[..., None]) + rgb("#33517c") * (.34 * (1 - pool[..., None])))
    return light(x, "#ff9d3c", pool ** 2 * .13)


def ace(i, n):   # the dark one is the original: this is the sunlit page
    g, sat = parts(i)
    ink = 1 - np.clip(g * 1.25, 0, 1)
    paper = on(np.broadcast_to(rgb("#f4e6c8"), i.shape), rgb("#e2bd84"), np.clip(YY / H * 1.1 - .2, 0, 1))
    lines = np.clip(np.hypot(*np.gradient(blur(g, 1.1))) * 9, 0, 1)
    back = on(paper, rgb("#4a2c18"), np.clip(lines * .85 + (1 - ink) ** 1.6 * .34, 0, 1))
    r = np.hypot(XX - W * .5, YY - H * .36)
    ray = .5 + .5 * np.sign(np.sin(np.arctan2(YY - H * .36, XX - W * .5) * 16))
    back = on(back, back * rgb("#ffcf8a"), ray * .5 * np.exp(-r / 900))
    back = light(back, "#ffb648", np.exp(-r / 260) * .4)
    warm = step(sat, .22, .45)
    return on(on(back, np.clip(i * 1.1, 0, 1), warm * (1 - step(n, .2, .5))), np.clip(i, 0, 1) ** .82, step(n, .2, .6))


def shadow(i, n):   # the dark one is the original: this is the same tree at sunrise
    g, _ = parts(i)
    x = np.clip(i, 0, 1) ** .62
    mist = (1 - n) * step(g, .04, .5)
    x = on(x, rgb("#f6d9c4"), mist * .5)
    x = light(x, "#ffd9a8", spot(.72, .3, .3) * (1 - n * .8) * .75)
    x = on(x, rgb("#f4e2d2"), step(YY / H, .55, .8) * (1 - n) * .28 * clouds(7, 90))
    return light(x, "#ffcf9a", rim(n, 1, -.5, 16) * .6)


SCENES = {"ironman/tony": (tony, "dark"), "ironman/comic": (comic, "dark"), "loki/loki": (loki, "dark"), "spiderman/spider": (spider, "dark"),
          "sekiro/temple": (temple, "dark"), "sekiro/shadow": (shadow, "light"), "thrones/snow": (snow, "dark"), "thrones/battle": (battle, "dark"),
          "onepiece/ace": (ace, "light"), "onepiece/wanted": (wanted, "dark")}


def one(root, path):
    scene, mode = SCENES[path]
    src = root / path
    img = np.asarray(Image.open(f"{src}.jpg").convert("RGB").resize((W, H)), np.float32) / 255
    dep = Image.open(f"{src}-d.jpg").convert("RGB").resize((W, H))
    out = scene(img, np.asarray(dep, np.float32)[..., 0] / 255)
    out = np.clip(out + np.random.default_rng(1).normal(0, .006, (H, W, 1)), 0, 1)   # grain: dark gradients don't band
    pic = Image.fromarray((out * 255).astype(np.uint8))
    pic.save(f"{src}-{mode}.jpg", quality=88, optimize=True, progressive=True)
    e = np.hypot(*np.gradient(blur((out @ LUM) * 255, 1.6)))
    e = np.clip(e / np.percentile(e, 99) * 255, 0, 255).astype(np.uint8)
    near = np.asarray(dep)[..., 0]
    Image.fromarray(np.dstack([near, e, near])).save(f"{src}-{mode}-d.jpg", quality=80)
    pic.resize((480, 300)).filter(ImageFilter.GaussianBlur(9)).save(f"{src}-{mode}-glass.jpg", quality=82)
    return f"{path}-{mode}"


def main():
    root, names = pathlib.Path(sys.argv[1]), sys.argv[2:]
    with concurrent.futures.ProcessPoolExecutor(4) as pool:
        for done in pool.map(one, *zip(*[(root, p) for p in SCENES if not names or p.split("/")[1] in names])):
            print(done)


if __name__ == "__main__":
    main()
