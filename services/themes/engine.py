"""Where worlds are, and `apply`: one world -> ~/.config/os-rise/current (a link, swapped in one step)."""
import concurrent.futures
import contextlib
import fcntl
import hashlib
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import tempfile

import outputs
from palette import colours, glass
from worldcheck import MODES, check_world, in_mode

HERE = pathlib.Path(__file__).resolve().parent
BUILTIN = HERE.parents[1] / "worlds"


class Problem(Exception):
    """A plain reason to tell the owner."""


def _xdg(name, default):
    return pathlib.Path(os.environ.get(name) or pathlib.Path.home() / default)


def settings_file():
    return pathlib.Path(os.environ.get("OS_RISE_SETTINGS") or _xdg("XDG_CONFIG_HOME", ".config") / "os-rise/settings.json")


def home():
    return settings_file().parent


def personal_dir():
    return pathlib.Path(os.environ.get("OS_RISE_WORLDS") or _xdg("XDG_DATA_HOME", ".local/share") / "os-rise/worlds")


def read_json(path, limit=1 << 16):
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read(limit + 1)
        if len(text) > limit:
            raise Problem(f"{pathlib.Path(path).name} is too big")
        return json.loads(text)
    except (ValueError, RecursionError) as e:
        raise Problem(f"{pathlib.Path(path).name} is not valid JSON") from e


def write(path, text):
    """Replace a file in one step, keeping its permissions."""
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".os-rise-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


@contextlib.contextmanager
def lock(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / ".theme-lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def worlds():
    """id -> (folder, world.json); the owner's own worlds win over built-in ones, as in core/Worlds.qml."""
    found = {}
    for base in (BUILTIN, personal_dir()):
        try:
            ids = read_json(base / "index.json")
        except (OSError, Problem):
            continue
        for i in ids if isinstance(ids, list) else []:
            if isinstance(i, str) and re.match(r"[a-z][a-z0-9-]{0,31}\Z", i):
                with contextlib.suppress(OSError, Problem):
                    found[i] = (base / i, read_json(base / i / "world.json"))
    return found


def world(world_id):
    found = worlds()
    if world_id not in found:
        raise Problem(f"there is no world called {world_id!r}; installed: {', '.join(found)}")
    folder, w = found[world_id]
    errors = check_world(w)
    if errors:
        raise Problem(f"{world_id} is not a valid world: " + "; ".join(errors))
    return folder, w


def chosen_mode():
    try:
        m = read_json(settings_file(), 1 << 22)["modules"]["world"]["options"]["mode"]
    except (OSError, Problem, KeyError, TypeError):
        m = ""
    return m if m in MODES else "dark"


def apply(world_id, picture=0, mode=None):
    """-> (folder, True when something changed, note)"""
    folder, w = world(world_id)
    w = in_mode(w, mode or chosen_mode())
    base = home()
    wallpaper = folder / w["pictures"][picture % len(w["pictures"])]["image"]
    solid, note = 1, ""
    try:
        solid = glass(colours(w), wallpaper)
    except (ImportError, OSError, ValueError, SyntaxError) as e:   # glass is decoration: solid windows always read
        note = f"windows stay solid: {'Pillow is not installed' if isinstance(e, ImportError) else e}"
    papirus = outputs.folder_source()
    code = b"".join((HERE / f).read_bytes() for f in ("outputs.py", "palette.py"))
    key = hashlib.sha256(code + json.dumps([w, str(base), solid, papirus and str(papirus.resolve())]).encode()).hexdigest()[:16]
    with lock(base):
        current, new = base / "current", base / f".current-{key}"
        if current.is_symlink() and os.readlink(current) == new.name and new.is_dir():
            return current, False, note
        tmp = pathlib.Path(tempfile.mkdtemp(dir=base, prefix=".current-new-"))
        try:
            for name, text in outputs.files(w, solid).items():
                (tmp / name).parent.mkdir(parents=True, exist_ok=True)
                (tmp / name).write_text(text, encoding="utf-8")
            try:
                places = outputs.folders(w, papirus, tmp / "icons") if papirus else []
            except (OSError, ValueError) as e:   # folders are decoration: the rest of the world still changes
                shutil.rmtree(tmp / "icons", ignore_errors=True)
                places, note = [], note or f"folders keep their colour: {e}"
            (tmp / "icons").mkdir(exist_ok=True)
            (tmp / "icons/index.theme").write_text(outputs.index_theme(colours(w), places), encoding="utf-8")
            tmp.chmod(0o755)
            shutil.rmtree(new, ignore_errors=True)
            tmp.rename(new)
            link = base / ".current-link"
            link.unlink(missing_ok=True)
            link.symlink_to(new.name)
            if current.is_dir() and not current.is_symlink():
                raise Problem(f"{current} is a real folder, not made by os-rise-theme; move it away first")
            os.replace(link, current)
        except BaseException:
            shutil.rmtree(tmp, ignore_errors=True)
            raise
        for old in base.glob(".current-*"):
            if old.name != new.name and old.is_dir() and not old.is_symlink():
                shutil.rmtree(old, ignore_errors=True)
    return current, True, note


def choose(world_id):
    """What the cockpit's own switch does: it watches this file and changes live."""
    world(world_id)
    path = settings_file()
    user = read_json(path, 1 << 22) if path.exists() else {}
    if not isinstance(user, dict):
        raise Problem("settings.json is not an object; fix it first")
    node = user
    for k in ("modules", "world", "options"):
        node = node.setdefault(k, {})
        if not isinstance(node, dict):
            raise Problem("settings.json has an unexpected shape; fix it first")
    node |= {"current": world_id, "picture": 0}
    write(path, json.dumps(user, indent=2, ensure_ascii=False) + "\n")


# --- open apps ---------------------------------------------------------------

def _mine(pid):
    """Only programs of this very session: a hidden test copy must never touch the real desktop's windows."""
    try:
        if os.stat(f"/proc/{pid}").st_uid != os.getuid():
            return False
        env = pathlib.Path(f"/proc/{pid}/environ").read_bytes().split(b"\0")
    except OSError:
        return False
    want = os.environ.get("WAYLAND_DISPLAY", "")
    return bool(want) and f"WAYLAND_DISPLAY={want}".encode() in env and f"HOME={pathlib.Path.home()}".encode() in env


def _run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None


def reload_kitty(prefix="/tmp/kitty"):
    """Recolour open terminals through kitty's own remote-control socket (<prefix>-<pid>). -> how many"""
    conf = home() / "current/kitty.conf"
    if not conf.is_file():
        return 0
    solid = re.search(r"^background_opacity (\S+)", conf.read_text(), re.M)[1]

    def recolour(s):
        pid = s.name.rsplit("-", 1)[1]
        if not (s.is_socket() and pid.isdigit() and _mine(pid)):
            return False
        r = _run("kitten", "@", "--to", f"unix:{s}", "set-colors", "--all", "--configured", str(conf))
        _run("kitten", "@", "--to", f"unix:{s}", "set-background-opacity", "--all", solid)
        return bool(r and r.returncode == 0)

    # All at once: one after another, the last of several terminals visibly trails the world.
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        return sum(pool.map(recolour, pathlib.Path(prefix).parent.glob(pathlib.Path(prefix).name + "-*")))


def icon_theme(now, linked, mode, changed):
    """The icon theme to choose, or None to leave it. Two names for the same icons: a new name makes GTK read them again."""
    if now in ("os-rise", "os-rise-b"):
        return ("os-rise-b" if now == "os-rise" else "os-rise") if changed else None
    if now not in ("Papirus-Dark", "Papirus-Light"):
        return None   # the owner's own choice
    want = "os-rise" if linked else f"Papirus-{mode.title()}"
    return want if want != now else None


def reload_apps(changed=True):
    """btop and cava re-read their colours on SIGUSR2, GTK 3 when the theme's name changes. Nothing else is told."""
    told = []
    for p in pathlib.Path("/proc").glob("[0-9]*") if changed else ():
        with contextlib.suppress(OSError, ValueError, StopIteration):
            name = (p / "comm").read_text().strip().strip(".").removesuffix("-wrapped")
            if name not in ("btop", "cava") or not _mine(p.name):
                continue
            caught = next(int(l.split()[1], 16) for l in (p / "status").read_text().splitlines() if l.startswith("SigCgt"))
            if caught >> (signal.SIGUSR2 - 1) & 1:   # a build that doesn't handle it would be killed by it
                os.kill(int(p.name), signal.SIGUSR2)
                told.append(name)
    # The two theme names hold the same files; swapping them makes GTK 3 read the files again.
    # Only when the owner's setup already uses them, and never from a test copy of the cockpit.
    if "OS_RISE_SETTINGS" not in os.environ:
        r = _run("dconf", "read", "/org/gnome/desktop/interface/gtk-theme")
        m = re.match(r"'os-rise-(dark|light)-([ab])'", r.stdout.strip()) if r else None
        if m:
            mode = (home() / "current/mode").read_text().strip()
            if changed or m[1] != mode:
                _run("dconf", "write", "/org/gnome/desktop/interface/color-scheme", f"'prefer-{mode}'")
                _run("dconf", "write", "/org/gnome/desktop/interface/gtk-theme", f"'os-rise-{mode}-{'b' if m[2] == 'a' else 'a'}'")
                told.append("gtk")
            icons = _run("dconf", "read", "/org/gnome/desktop/interface/icon-theme")
            linked = all((_xdg("XDG_DATA_HOME", ".local/share") / f"icons/{n}/48x48/places").is_dir() for n in ("os-rise", "os-rise-b"))
            new = icon_theme(icons.stdout.strip().strip("'"), linked, mode, changed) if icons else None
            if new:
                _run("dconf", "write", "/org/gnome/desktop/interface/icon-theme", f"'{new}'")
    return told
