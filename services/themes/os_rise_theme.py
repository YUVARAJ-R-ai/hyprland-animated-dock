"""Worlds for the whole computer.

  os-rise-theme list
  os-rise-theme use <id>                     switch the cockpit and every app
  os-rise-theme apply <id> [--picture N] [--mode dark|light]   only write the app files (~/.config/os-rise/current)
  os-rise-theme check <pack or folder>
  os-rise-theme export <id> <file.osrise> [--shareable]
  os-rise-theme install <file.osrise> [--replace]
  os-rise-theme link vscode|obsidian|mpv <path>     let one app's own settings follow (keeps a backup)
  os-rise-theme unlink vscode|obsidian|mpv <path>   take that out again
"""
import argparse
import sys

import engine
from engine import Problem


def run(argv):
    ap = argparse.ArgumentParser(prog="os-rise-theme", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="command")

    def command(name, *names):
        p = sub.add_parser(name)
        for n in names:
            p.add_argument(n)
        return p
    command("list")
    command("use", "id")
    p = command("apply", "id")
    p.add_argument("--picture", type=int, default=0)
    p.add_argument("--mode", choices=engine.MODES, help="dark or light; without it, the one chosen in the cockpit")
    p.add_argument("--live", action="store_true", help="also recolour open btop, cava and GTK 3 windows")
    command("kitty").add_argument("socket", nargs="?", default="/tmp/kitty", help="recolour open terminals")
    command("check", "pack")
    command("export", "id", "file").add_argument("--shareable", action="store_true")
    command("install", "file").add_argument("--replace", action="store_true")
    for name in ("link", "unlink"):
        p = sub.add_parser(name)
        p.add_argument("app", choices=("vscode", "obsidian", "mpv"))
        p.add_argument("path")
    a = ap.parse_args(argv)

    if a.cmd == "list":
        try:
            now = engine.read_json(engine.settings_file(), 1 << 22)["modules"]["world"]["options"]["current"]
        except (OSError, Problem, KeyError, TypeError):
            now = "ink"
        for i, (_, w) in engine.worlds().items():
            bad = "  (not valid)" if engine.check_world(w) else "  personal" if w["personal"] else ""
            print(f"{'*' if i == now else ' '} {i:<12} {w['name'] if not bad.startswith('  (') else ''}{bad}")
    elif a.cmd in ("use", "apply"):
        import links
        if a.cmd == "use":
            engine.choose(a.id)
        folder, changed, note = engine.apply(a.id, getattr(a, "picture", 0), getattr(a, "mode", None))
        problems = links.refresh()
        if a.cmd == "use" or a.live:
            engine.reload_apps(changed)
            if a.cmd == "use":
                engine.reload_kitty()
        print(f"{a.id}: {'written to' if changed else 'already in'} {folder}")
        for m in [note, *problems]:
            if m:
                print(f"os-rise-theme: {m}", file=sys.stderr)
    elif a.cmd == "kitty":
        print(engine.reload_kitty(a.socket))
    elif a.cmd in ("check", "export", "install"):
        import packs
        if a.cmd == "check":
            w, data = packs.load(a.pack)
            why = packs.why_personal(w)
            print(f"{w['name']}: good, {len(data)} files, {sum(map(len, data.values())) / 1e6:.1f} MB; " + (f"{packs.PERSONAL}: {why}" if why else "may be shared"))
        elif a.cmd == "export":
            why = packs.export(a.id, a.file, a.shareable)
            print(f"{a.file}: " + (f"{packs.PERSONAL}: {why}" if why else "may be shared"))
        else:
            w = packs.install(a.file, a.replace)
            print(f"installed {w['name']}; switch to it with: os-rise-theme use {w['id']}")
    else:
        import links
        if a.cmd == "link":
            p, keep = links.link(a.app, a.path)
            print(f"{p} follows the world now." + (f" Backup: {keep}" if keep else ""))
        else:
            print(f"{links.unlink(a.app, a.path)} is back to your own settings.")


def main(argv=None):
    try:
        run(argv)
    except (Problem, OSError) as e:
        sys.exit(f"os-rise-theme: {e}")


if __name__ == "__main__":
    main()
