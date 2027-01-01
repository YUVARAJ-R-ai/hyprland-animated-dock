"""Apps whose settings belong to the owner (marked † in the design). Touched only after `link`, which is their yes:
one marked block or one listed file, a backup first, and `unlink` takes exactly that out again."""
import json
import pathlib
import re
import time

from engine import Problem, home, read_json, write

SKIP = r"(?:\s|//[^\n]*(?:\n|$)|/\*.*?\*/)*"
BLOCKS = {   # kind -> (first line, last line) of our block
    "vscode": ("  // os-rise: begin (made by os-rise-theme, replaced when the world changes)", "  // os-rise: end"),
    "mpv": ("# os-rise: begin", "# os-rise: end"),
}
KINDS = ("vscode", "obsidian", "mpv")


def _registry():
    return home() / "links.json"


def linked():
    try:
        rows = read_json(_registry())
    except (OSError, Problem):
        return []
    return [r for r in rows if isinstance(r, dict) and r.get("kind") in KINDS and isinstance(r.get("path"), str)] if isinstance(rows, list) else []


def _target(kind, path):
    p = pathlib.Path(path).expanduser().absolute()
    if kind == "vscode" and p.is_dir():
        p = next((q for q in (p / "settings.json", p / "User/settings.json") if q.exists()), p / "settings.json")
    if kind == "mpv" and p.is_dir():
        p = p / "mpv.conf"
    if kind == "obsidian":
        if not (p / ".obsidian").is_dir():
            raise Problem(f"{p} is not an Obsidian vault (it has no .obsidian folder)")
        return p
    if p.is_symlink() or not p.is_file():
        raise Problem(f"{p} is " + ("a link, probably managed by Nix, so it can't be changed here" if p.is_symlink() else "not a file"))
    return p


def _without(kind, text):
    a, b = (re.escape(x.strip()) for x in BLOCKS[kind])
    return re.sub(rf"\n[ \t]*{a}\r?\n.*?\n[ \t]*{b}\r?\n", "", text, flags=re.S)


def _with(kind, text):
    a, b = BLOCKS[kind]
    if kind == "mpv":
        return f"{text}\n{a}\ninclude=\"{home() / 'current/mpv.conf'}\"\n{b}\n"
    ours = json.loads((home() / "current/vscode.json").read_text())
    m = re.match(SKIP + r"\{", text, re.S)
    if not m:
        raise Problem("the settings file doesn't look like VS Code settings; nothing was changed")
    for k in ours:
        if re.search(rf'"{re.escape(k)}"\s*:', text):
            raise Problem(f"you already have your own {k} there; remove it first, so nothing of yours is overridden")
    more = not re.match(SKIP + r"\}", text[m.end():], re.S)
    rows = [f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in ours.items()]
    return text[:m.end()] + f"\n{a}\n" + ",\n".join(rows) + ("," if more else "") + f"\n{b}\n" + text[m.end():]


def _snippets(vault, on):
    """Turn our snippet on or off in the vault's own list, leaving every other setting."""
    f = vault / ".obsidian/appearance.json"
    look = read_json(f, 1 << 20) if f.exists() else {}
    if not isinstance(look, dict) or not isinstance(look.get("enabledCssSnippets", []), list):
        raise Problem(f"{f} has an unexpected shape; nothing was changed")
    have = look.get("enabledCssSnippets", [])
    if on != ("os-rise" in have):
        look["enabledCssSnippets"] = [*have, "os-rise"] if on else [s for s in have if s != "os-rise"]
        write(f, json.dumps(look, indent=2, ensure_ascii=False))


def _refresh(kind, p):
    if kind == "obsidian":
        snippet, css = p / ".obsidian/snippets/os-rise.css", (home() / "current/obsidian.css").read_text()
        if not snippet.exists() or snippet.read_text() != css:
            write(snippet, css)
        return
    text = _read(p)
    new = _with(kind, _without(kind, text))
    if new != text:
        write(p, new)


def _read(p):
    with open(p, encoding="utf-8", newline="") as f:   # keep Windows line ends as they are
        return f.read()


def _backup(kind, p):
    f = p / ".obsidian/appearance.json" if kind == "obsidian" else p
    if not f.exists():
        return None
    keep = home() / "backups" / f"{kind}-{time.strftime('%Y%m%d-%H%M%S')}-{time.time_ns() % 10**6:06}-{f.name}"
    write(keep, _read(f))
    return keep


def link(kind, path):
    """-> (path that follows the world, backup or None)"""
    if not (home() / "current").is_dir():
        raise Problem("no world has been applied yet; run `os-rise-theme apply <id>` first")
    p = _target(kind, path)
    if any(r == {"kind": kind, "path": str(p)} for r in linked()):
        _refresh(kind, p)
        return p, None
    keep = _backup(kind, p)
    _refresh(kind, p)
    if kind == "obsidian":
        _snippets(p, True)
    write(_registry(), json.dumps([*linked(), {"kind": kind, "path": str(p)}], indent=2) + "\n")
    return p, keep


def unlink(kind, path):
    p = pathlib.Path(path).expanduser().absolute()
    rows = linked()
    mine = [r for r in rows if r["kind"] == kind and pathlib.Path(r["path"]) in (p, p / "settings.json", p / "User/settings.json", p / "mpv.conf")]
    if not mine:
        raise Problem(f"{p} is not linked")
    p = pathlib.Path(mine[0]["path"])
    if kind == "obsidian":
        _snippets(p, False)
        (p / ".obsidian/snippets/os-rise.css").unlink(missing_ok=True)
    elif p.is_file():
        write(p, _without(kind, _read(p)))
    write(_registry(), json.dumps([r for r in rows if r != mine[0]], indent=2) + "\n")
    return p


def refresh():
    """After a switch: every linked file follows. -> plain problems; one bad file never stops the others."""
    bad = []
    for r in linked():
        p = pathlib.Path(r["path"])
        try:
            if not p.exists():
                raise Problem("it is gone")
            _refresh(r["kind"], p)
        except (Problem, OSError, ValueError) as e:
            bad.append(f"{p}: {e}")
    return bad
