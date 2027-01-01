"""Checks one world (theme) description: format, colour meaning, text contrast. No third-party imports."""

import colorsys
import re

COLOURS = ("you", "agent", "ink", "panel", "agentPanel", "paper", "muted", "line", "amber", "accent", "hot", "hotFg",
           "over", "ground", "drawing", "win", "winFg", "winAccent")
KINDS = {
    "shape": ("suit", "wash", "parchment", "plates", "web", "poster", "ink"),
    "transition": ("assemble", "cuts", "burn", "drawn", "web", "wave", "wash"),
    "cockpit": ("dial", "strokes", "banners"),
    "music": ("reactor", "circle", "snow", "threads", "strings", "sea", "strokes"),
    "motion": ("snap", "glide", "weight"),
}
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
PLAIN = re.compile(r"[^\x00-\x1f\x7f<>\"\\`$]{0,80}\Z")   # names are shown as text and written into app settings
HEX = re.compile(r"#[0-9a-fA-F]{6}\Z")


def _rgb(h):
    return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))


def contrast(a, b):
    def lum(h):
        return sum(w * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for w, v in zip((.2126, .7152, .0722), _rgb(h)))
    x, y = sorted((lum(a), lum(b)))
    return (y + .05) / (x + .05)


def _hue(h):
    return colorsys.rgb_to_hsv(*_rgb(h))[0] * 360


MODES = ("dark", "light")


def in_mode(w, mode):
    """The world by day or by night: what its "light" or "dark" part says, over the rest."""
    m = w.get(mode) or {}
    out = {k: v for k, v in w.items() if k not in MODES}
    return out | {"colors": {**w["colors"], **m.get("colors", {})}, "pictures": m.get("pictures") or w["pictures"]}


def pictures(w):
    """Every picture of the world, in both modes."""
    return [*w["pictures"], *(p for m in MODES for p in (w.get(m) or {}).get("pictures", []))]


def check_world(w):
    """-> list of plain reasons; empty means the world is valid in both modes."""
    if not isinstance(w, dict):
        return ["not a JSON object"]
    e = _check(w)
    for m in MODES if not e else ():
        part = w.get(m, {})
        if not (isinstance(part, dict) and set(part) <= {"colors", "pictures"} and isinstance(part.get("colors", {}), dict) and isinstance(part.get("pictures", []), list)):
            e.append(f"{m} must hold only colors and pictures")
        elif part.get("pictures") and len(part["pictures"]) != len(w["pictures"]):
            e.append(f"{m} needs as many pictures as the world has")
        else:
            e += [f"{m}: {x}" for x in _check(in_mode(w, m))]
    return e


def _check(w):
    e = []
    if w.get("format") != 1:
        e.append("format must be 1")
    if not isinstance(w.get("id"), str) or not re.match(r"[a-z][a-z0-9-]{0,31}\Z", w["id"]):
        e.append("id must be lower-case letters, digits and dashes")
    if not isinstance(w.get("name"), str) or not w["name"]:
        e.append("name missing")
    for k in ("name", "author", "license"):
        if not isinstance(w.get(k, ""), str) or not PLAIN.match(w.get(k, "")):
            e.append(f"{k} must be plain text of at most 80 characters")
    if not isinstance(w.get("personal"), bool):
        e.append("personal must be true or false")
    for k, allowed in KINDS.items():
        if w.get(k) not in allowed:
            e.append(f"{k} must be one of {', '.join(allowed)}")
    r = w.get("radius")
    if not isinstance(r, int) or isinstance(r, bool) or not 0 <= r <= 40:
        e.append("radius must be 0-40")
    c = w.get("corners")
    if not (isinstance(c, list) and len(c) == 4 and all(isinstance(x, int) and 0 <= x <= 60 for x in c)):
        e.append("corners must be four numbers from 0 to 60")
    pics = w.get("pictures")
    if not isinstance(pics, list) or not pics:
        e.append("pictures missing")
        pics = []
    files = []
    for p in pics:
        if not isinstance(p, dict) or not all(isinstance(p.get(k), str) for k in ("image", "depth", "glass")):
            e.append("each picture needs image, depth and glass")
        else:
            files += [p["image"], p["depth"], p["glass"]]
    fonts = w.get("fonts") if isinstance(w.get("fonts"), dict) else {}
    for k in ("title", "read"):
        if not isinstance(fonts.get(k), str) or not PLAIN.match(fonts[k]):
            e.append(f"fonts.{k} missing or not plain text")
    ff = fonts.get("files", [])
    files += ff if isinstance(ff, list) else [None]
    for f in files:
        if not isinstance(f, str) or not SAFE_NAME.match(f):
            e.append(f"unsafe file name {f!r}")
    col = w.get("colors") if isinstance(w.get("colors"), dict) else {}
    bad = [k for k in COLOURS if not isinstance(col.get(k), str) or not HEX.match(col[k])]
    if bad:
        return e + [f"colours missing or not #rrggbb: {', '.join(bad)}"]
    if not (_hue(col["you"]) <= 65 or _hue(col["you"]) >= 330):
        e.append("the 'you' colour must be warm")
    if not 145 <= _hue(col["agent"]) <= 270:
        e.append("the 'agent' colour must be cool")
    if sum(abs(a - b) for a, b in zip(_rgb(col["agent"]), _rgb(col["accent"]))) < .2:
        e.append("the 'agent' colour is too close to the accent")
    for fg, bg, need in (("paper", "ink", 7), ("paper", "panel", 7), ("paper", "agentPanel", 7), ("winFg", "win", 7), ("over", "ground", 7),
                         ("muted", "panel", 4.5), ("hotFg", "hot", 4.5), ("you", "panel", 3), ("agent", "agentPanel", 3)):
        got = contrast(col[fg], col[bg])
        if got < need:
            e.append(f"{fg} on {bg} is hard to read ({got:.1f}, needs {need})")
    return e
