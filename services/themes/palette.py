"""One world's colours -> colours for apps. Everything is measured, not guessed: see `colours`."""
import colorsys

from worldcheck import contrast


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def mix(a, b, t):
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(rgb(a), rgb(b)))


def worst(c, grounds):
    return min(contrast(c, g) for g in grounds)


def readable(c, grounds, need):
    """The colour nearest to `c`, in its own hue, that reads on every ground."""
    end = "#ffffff" if contrast(grounds[0], "#ffffff") > contrast(grounds[0], "#000000") else "#000000"
    for i in range(101):
        got = mix(c, end, i / 100)
        if worst(got, grounds) >= need:
            return got
    return end


def _hue(h):
    r, g, b = (v / 255 for v in rgb(h))
    return colorsys.rgb_to_hls(r, g, b)


def _tone(hue, light, sat):
    return "#" + "".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(hue / 360, light, sat))


def glass(p, picture):
    """How solid a see-through window must be (0.6 to 1) for its text to read over this wallpaper, blurred."""
    from PIL import Image
    with Image.open(picture) as im:
        cells = im.convert("RGB").resize((48, 30), Image.BOX).tobytes()   # smaller than the blur, so never too hopeful
    paper = p["bg"]
    seen = ["#" + cells[i:i + 3].hex() for i in range(0, len(cells), 3)]
    light = lambda c: contrast(c, "#000000")
    worst = (max if p["dark"] else min)(seen, key=light)
    fits = lambda c: light(c) <= light(p["glass"]) if p["dark"] else light(c) >= light(p["glass"])
    return next((s / 100 for s in range(60, 100) if fits(mix(worst, paper, s / 100))), 1)


def colours(world):
    c = world["colors"]
    bg, fg, accent = c["win"], c["winFg"], c["winAccent"]
    dark = contrast(bg, "#ffffff") > contrast(bg, "#000000")
    # The furthest the wallpaper may lift the ground of a see-through window (glass() keeps to it), so text still reads there.
    glass = next((mix(bg, fg, s / 100) for s in range(20, 11, -1) if contrast(fg, mix(bg, fg, s / 100)) >= 7), mix(bg, fg, .11))
    surface = mix(bg, fg, .06)
    raised = mix(bg, fg, .11)
    grounds = [bg, glass, surface, raised]
    sat = min(.62, max(.38, _hue(accent)[2]))   # a loud world gets loud colours, a quiet one quiet
    light = .66 if dark else .36

    def tone(hue, lift=0):
        # A little of the world's accent in each keeps the sixteen in one family.
        return readable(mix(_tone(hue, light + (lift if dark else -lift), sat), accent, .2), grounds, 4.5)

    hues = (4, 128, 42, 214, 312, 184)   # red green yellow blue magenta cyan
    normal, bright = [tone(h) for h in hues], [tone(h, .1) for h in hues]
    dim = readable(mix(bg, fg, .5), grounds, 4.5)
    # Colour 0 is the ground itself: programs print it *on* the other colours (the prompt, yazi's mode), where it must read.
    ansi = [bg, *normal, mix(fg, bg, .08), dim, *bright, fg]
    ansi[7] = readable(ansi[7], grounds, 7)
    sel = next(mix(bg, accent, s / 100) for s in range(34, -1, -1) if contrast(fg, mix(bg, accent, s / 100)) >= 7)
    strong = readable(accent, grounds, 4.5)
    return {
        "dark": dark, "bg": bg, "fg": readable(fg, grounds, 7), "glass": glass, "surface": surface, "raised": raised, "sel": sel,
        "line": mix(bg, fg, .2), "dim": dim, "accent": strong, "onAccent": bg if contrast(bg, strong) >= 4.5 else readable(bg, [strong], 4.5),
        "you": readable(c["you"], grounds, 4.5), "agent": readable(c["agent"], grounds, 4.5),
        "red": normal[0], "green": normal[1], "yellow": normal[2], "blue": normal[3], "magenta": normal[4], "cyan": normal[5], "ansi": ansi,
    }
