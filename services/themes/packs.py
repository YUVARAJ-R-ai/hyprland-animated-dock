"""World packs: one .osrise file (a zip of flat files, no program code). Every pack is treated as hostile until checked."""
import json
import os
import pathlib
import shutil
import stat
import struct
import tempfile
import zipfile

from engine import BUILTIN, Problem, lock, personal_dir, read_json, world, write
from worldcheck import SAFE_NAME, check_world, pictures

LIMIT = 40 * 1000 * 1000   # both as a file and unpacked
MAX_FILES, MAX_SIDE = 200, 8192
KINDS = {".json", ".jpg", ".png", ".ttf", ".otf", ".wav", ".txt"}
PERSONAL = "personal, not for sharing"


def _picture_size(data):
    """(width, height) from the header alone, so a tiny file that unpacks to gigabytes is never opened."""
    if data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        return struct.unpack(">II", data[16:24])
    if data[:3] == b"\xff\xd8\xff":
        i = 2
        while i + 9 <= len(data) and data[i] == 0xFF:
            kind, size = data[i + 1], struct.unpack(">H", data[i + 2:i + 4])[0]
            if 0xC0 <= kind <= 0xCF and kind not in (0xC4, 0xC8, 0xCC):
                h, w = struct.unpack(">HH", data[i + 5:i + 9])
                return w, h
            i += 2 + size
    return None


def _check_file(name, data):
    kind = pathlib.PurePosixPath(name).suffix
    if kind in (".jpg", ".png"):
        size = _picture_size(data)
        if not size or (kind == ".png") != (data[:1] == b"\x89"):
            return f"{name} is not a real picture"
        if not all(0 < s <= MAX_SIDE for s in size):
            return f"{name} is {size[0]}x{size[1]}; {MAX_SIDE} is the most on a side"
    elif kind in (".ttf", ".otf"):
        if data[:4] not in (b"\0\1\0\0", b"OTTO", b"true"):
            return f"{name} is not a real font"
    elif kind == ".wav":
        if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
            return f"{name} is not a real sound"
    else:
        try:
            data.decode("utf-8")
        except UnicodeDecodeError:
            return f"{name} is not plain text"
    return None


def _from_zip(path):
    try:
        if path.stat().st_size > LIMIT:
            raise Problem("the pack is over 40 MB")
        with zipfile.ZipFile(path) as z:
            infos = z.infolist()
            if len(infos) > MAX_FILES:
                raise Problem(f"the pack holds over {MAX_FILES} files")
            for i in infos:
                name = i.orig_filename
                if name != i.filename or not SAFE_NAME.match(name):
                    raise Problem(f"unsafe file name {name!r}: a pack may only hold plain files, no folders")
                mode = i.external_attr >> 16
                if stat.S_IFMT(mode) not in (0, stat.S_IFREG):
                    raise Problem(f"{name} is a link or special file")
                if i.flag_bits & 1:
                    raise Problem(f"{name} is locked with a password")
                if i.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
                    raise Problem(f"{name} uses an unknown compression")
                if pathlib.PurePosixPath(name).suffix not in KINDS:
                    raise Problem(f"{name}: this kind of file is not allowed in a pack")
            names = [i.filename.lower() for i in infos]
            if len(set(names)) != len(names):
                raise Problem("two files in the pack have the same name")
            if sum(i.file_size for i in infos) > LIMIT:
                raise Problem("the pack unpacks to over 40 MB")
            out, left = {}, LIMIT
            for i in infos:   # the sizes above are only claims: count what really comes out
                with z.open(i) as f:
                    out[i.filename] = f.read(left + 1)
                left -= len(out[i.filename])
                if left < 0:
                    raise Problem("the pack unpacks to over 40 MB")
            return out
    except (zipfile.BadZipFile, zipfile.LargeZipFile, EOFError, NotImplementedError, RuntimeError, struct.error, ValueError) as e:
        raise Problem(f"not a readable .osrise file ({e})") from e
    except Exception as e:
        if type(e).__name__ == "error":   # zlib.error
            raise Problem("the pack is damaged") from e
        raise


def _from_folder(path):
    out, left = {}, LIMIT
    for p in sorted(path.iterdir()):
        if p.is_symlink() or not p.is_file():
            raise Problem(f"{p.name} is a link or folder; a pack may only hold plain files")
        if not SAFE_NAME.match(p.name) or p.suffix not in KINDS:
            raise Problem(f"{p.name}: this name or kind of file is not allowed in a pack")
        left -= p.stat().st_size
        if left < 0 or len(out) >= MAX_FILES:
            raise Problem(f"over 40 MB or {MAX_FILES} files")
        out[p.name] = p.read_bytes()
    return out


def load(path):
    """-> (world.json, {name: bytes}); raises Problem with a plain reason."""
    path = pathlib.Path(path)
    if not path.exists():
        raise Problem(f"{path} does not exist")
    data = _from_folder(path) if path.is_dir() else _from_zip(path)
    if "world.json" not in data:
        raise Problem("world.json is missing")
    if len(data["world.json"]) > 1 << 16:
        raise Problem("world.json is too big")
    try:
        w = json.loads(data["world.json"].decode("utf-8"))
    except (ValueError, RecursionError) as e:
        raise Problem("world.json is not valid JSON") from e
    errors = check_world(w)
    if not errors:
        needed = [p[k] for p in pictures(w) for k in ("image", "depth", "glass")] + w["fonts"].get("files", [])
        errors = [f"{n} is missing" for n in dict.fromkeys(needed) if n not in data]
        errors += [f"{p[k]} must be a picture" for p in pictures(w) for k in ("image", "depth", "glass") if pathlib.PurePosixPath(p[k]).suffix not in (".jpg", ".png")]
        errors += [f"{n} must be a font" for n in w["fonts"].get("files", []) if pathlib.PurePosixPath(n).suffix not in (".ttf", ".otf")]
    errors += [e for e in (_check_file(n, d) for n, d in data.items()) if e]
    if errors:
        raise Problem("; ".join(errors[:6]))
    return w, data


def why_personal(w):
    """-> plain reason the world can't be shared, or "" """
    if w["personal"]:
        return "this world is marked personal: it uses other people's characters or pictures"
    if not w.get("author"):
        return "it names no author"
    sources = w.get("sources") if isinstance(w.get("sources"), dict) else {}
    unknown = [f for f in w["fonts"].get("files", []) if not isinstance(sources.get(f), str) or not sources[f].strip()]
    return f"no source and licence is given for {', '.join(unknown)}" if unknown else ""


def export(world_id, target, shareable=False):
    """-> "" or the reason the pack is labelled personal"""
    target = pathlib.Path(target).expanduser()
    if target.suffix != ".osrise":
        raise Problem("the file name must end in .osrise")
    if not target.parent.is_dir():
        raise Problem(f"the folder {target.parent} does not exist")
    folder, w = world(world_id)
    reason = why_personal(w)
    if reason and shareable:
        raise Problem(f"{w['name']} can't be exported for sharing: {reason}")
    wanted = {"world.json", *(p[k] for p in pictures(w) for k in ("image", "depth", "glass")), *w["fonts"].get("files", [])}
    wanted |= {p.name for p in folder.iterdir() if p.suffix == ".wav" or p.name == "preview.jpg"}
    sources = w.get("sources") if isinstance(w.get("sources"), dict) else {}
    own = f"made by {w['author']}" if w.get("author") and not w["personal"] else "source not recorded"
    lines = [f"{w['name']}, a world for OS Rise", f"Author: {w.get('author') or 'not given'}", f"Licence: {w.get('license') or 'not given'}",
             f"Use: {PERSONAL} ({reason})" if reason else "Use: may be shared under the licence above", ""]
    lines += [f"{n}: {sources.get(n) or own}" for n in sorted(wanted - {"world.json"})]
    fd, tmp = tempfile.mkstemp(dir=target.parent, prefix=".os-rise-")
    try:
        with os.fdopen(fd, "wb") as f, zipfile.ZipFile(f, "w", zipfile.ZIP_DEFLATED, strict_timestamps=False) as z:
            for n in sorted(wanted):
                p = folder / n
                if p.is_symlink() or not p.is_file():
                    raise Problem(f"{n} is missing")
                z.write(p, n, zipfile.ZIP_STORED if p.suffix == ".jpg" else None)
            z.writestr("licences.txt", "\n".join(lines) + "\n")
            if reason:
                z.comment = PERSONAL.encode()
        load(tmp)   # never hand out a pack that install would refuse
        os.chmod(tmp, 0o644)
        os.replace(tmp, target)
    except BaseException:
        os.unlink(tmp)
        raise
    return reason


def install(path, replace=False):
    """-> the installed world.json. Nothing changes unless everything is fine."""
    path = pathlib.Path(path)
    if path.is_dir():
        raise Problem("install takes a .osrise file")
    w, data = load(path)
    base, i = personal_dir(), w["id"]
    if (BUILTIN / i).exists():
        raise Problem(f"{i} is the name of a built-in world")
    with lock(base):
        index, target = base / "index.json", base / i
        ids = read_json(index) if index.exists() else []
        if not isinstance(ids, list):
            raise Problem(f"{index} is damaged; fix it first")
        if (target.exists() or target.is_symlink()) and not replace:
            raise Problem(f"a world called {i} is already installed; add --replace to put this one in its place")
        tmp, old = pathlib.Path(tempfile.mkdtemp(dir=base, prefix=".new-")), None
        try:
            for name, content in data.items():
                (tmp / name).write_bytes(content)
            tmp.chmod(0o755)
            if target.exists():
                old = pathlib.Path(tempfile.mkdtemp(dir=base, prefix=".old-")) / i
                target.rename(old)
            tmp.rename(target)
            write(index, json.dumps(ids if i in ids else [*ids, i]) + "\n")
        except BaseException:
            shutil.rmtree(tmp, ignore_errors=True)
            if old and old.exists():
                shutil.rmtree(target, ignore_errors=True)
                old.rename(target)
            elif target.exists() and i not in ids:
                shutil.rmtree(target, ignore_errors=True)
            raise
        finally:
            if old:
                shutil.rmtree(old.parent, ignore_errors=True)
    return w
