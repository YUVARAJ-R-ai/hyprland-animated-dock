"""The theme engine, packs and links. Everything happens in temporary folders."""
import json
import os
import pathlib
import shutil
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile

HERE = pathlib.Path(__file__).resolve()
REPO = HERE.parents[2] if (HERE.parents[2] / "shell/services/themes").is_dir() else HERE.parents[1]   # inside OS Rise, or the repo of its own
SHELL = REPO / "shell" if (REPO / "shell").is_dir() else REPO
sys.path.insert(0, str(SHELL / "services/themes"))
import engine  # noqa: E402
import links  # noqa: E402
import outputs  # noqa: E402
import packs  # noqa: E402
from palette import colours, glass, mix  # noqa: E402
from worldcheck import check_world, contrast, in_mode, pictures  # noqa: E402

INK = json.loads((SHELL / "worlds/ink/world.json").read_text())
RECIPES = [json.loads(f.read_text()) for f in sorted((REPO / "tools/worlds/recipes").glob("*.json"))]


class Case(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)
        self.worlds = self.tmp / "worlds"
        self.old = dict(os.environ)
        self.addCleanup(lambda: (os.environ.clear(), os.environ.update(self.old)))
        os.environ |= {"HOME": str(self.tmp / "home"), "XDG_CONFIG_HOME": str(self.tmp / "config"), "OS_RISE_WORLDS": str(self.worlds)}
        os.environ.pop("OS_RISE_SETTINGS", None)
        self.home = self.tmp / "config/os-rise"

    def refuse(self, reason, f, *a, **k):
        with self.assertRaises(engine.Problem) as e:
            f(*a, **k)
        self.assertIn(reason, str(e.exception))


class Colours(unittest.TestCase):
    def test_every_world_reads_well(self):
        self.assertEqual(len(RECIPES), 6)
        for w, mode in [(in_mode(w, m), m) for w in [INK, *RECIPES] for m in ("dark", "light")]:
            p = colours(w)
            self.assertEqual(p["dark"], mode == "dark", w["id"])   # apps follow the mode too
            grounds = [p["bg"], p["glass"], p["surface"], p["raised"]]   # glass = the most the wallpaper may show through
            with self.subTest(w["id"], mode=mode):
                for g in [*grounds[:3], p["sel"]]:
                    self.assertGreaterEqual(contrast(p["fg"], g), 7)
                for c in [*p["ansi"][1:], p["dim"], p["accent"], p["you"], p["agent"]]:
                    for g in grounds:
                        self.assertGreaterEqual(contrast(c, g), 4.5)
                for c in p["ansi"][1:]:   # colour 0 is printed on the others
                    self.assertGreaterEqual(contrast(p["ansi"][0], c), 4.5)
                self.assertGreaterEqual(contrast(p["onAccent"], p["accent"]), 4.5)
                self.assertEqual(len(set(p["ansi"][1:7])), 6)


class Glass(unittest.TestCase):
    def test_text_reads_over_any_wallpaper(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            for w in [in_mode(w, m) for w in [INK, *RECIPES] for m in ("dark", "light")]:
                p = colours(w)
                for c in ("#ffffff", "#000000", w["colors"]["you"]):
                    Image.new("RGB", (96, 60), c).save(f"{d}/p.png")
                    s = glass(p, f"{d}/p.png")
                    with self.subTest(w["id"], dark=p["dark"], wallpaper=c, solid=s):
                        ground = mix(c, p["bg"], s)
                        self.assertGreaterEqual(contrast(p["fg"], ground), 6.9)   # rounding of the colour
                        self.assertGreaterEqual(contrast(p["dim"], ground), 4.4)
                        self.assertLess(s, 1)

    def test_luciole_colours_are_complete(self):
        import tomllib
        c = tomllib.loads(outputs.luciole(colours(INK)))["colors"]
        self.assertEqual(len(c), 28)
        for k in c:
            if k.startswith("on_") and k[3:] in c:
                self.assertGreaterEqual(contrast(c[k], c[k[3:]]), 4.5, k)


class Modes(unittest.TestCase):
    def test_every_world_has_two_versions_of_every_picture(self):
        for w in [INK, *RECIPES]:
            dark, light = (in_mode(w, m) for m in ("dark", "light"))
            self.assertEqual(len(dark["pictures"]), len(light["pictures"]))
            for d, l in zip(dark["pictures"], light["pictures"]):
                self.assertFalse(set(d.values()) & set(l.values()), w["id"])

    def test_a_world_without_modes_is_the_same_in_both(self):
        w = {k: v for k, v in INK.items() if k not in ("dark", "light")}
        self.assertEqual(in_mode(w, "light"), w)

    def test_bad_modes_are_refused(self):
        self.assertEqual(check_world(INK), [])
        for bad, why in (([], "light must"), ({"colors": {"paper": INK["colors"]["ink"]}}, "light: paper on"),
                         ({"pictures": INK["pictures"][:1]}, "as many pictures"), ({"shape": "web"}, "light must"),
                         ({"pictures": [{"image": "../x", "depth": "a", "glass": "b"}] * 3}, "unsafe")):
            self.assertIn(why, "; ".join(check_world({**INK, "light": bad})))


class Apply(Case):
    def test_writes_only_current_and_is_idempotent(self):
        folder, changed, _ = engine.apply("ink")
        self.assertTrue(changed)
        self.assertEqual(folder, self.home / "current")
        for f in ("kitty.conf", "luciole/colors.toml", "luciole/config.toml", "yazi/flavor.toml", "btop.theme", "cava", "gtk-3.0.css", "gtk-4.0.css", "qt5ct.conf", "qt6ct.conf", "OSRise.colors", "mpv.conf", "walker.css", "vscode.json", "obsidian.css", "nvim/colors/os-rise.lua", "mark", "mode"):
            self.assertTrue((folder / f).stat().st_size, f)
        before = (folder / "kitty.conf").stat().st_mtime_ns
        self.assertFalse(engine.apply("ink")[1])
        self.assertEqual((folder / "kitty.conf").stat().st_mtime_ns, before)
        engine.apply("ink", 1)
        self.assertEqual(len(list(self.home.glob(".current-*"))), 1)   # old ones are cleared
        self.assertEqual([p.name for p in (self.tmp / "config").iterdir()], ["os-rise"])
        self.assertFalse((self.tmp / "home").exists())

    def test_unknown_or_bad_world_changes_nothing(self):
        engine.apply("ink")
        before = os.readlink(self.home / "current")
        self.refuse("no world called", engine.apply, "../ink")
        (self.worlds / "bad").mkdir(parents=True)
        (self.worlds / "index.json").write_text('["bad", "../../etc", 3]')
        (self.worlds / "bad/world.json").write_text(json.dumps(INK | {"id": "bad", "colors": INK["colors"] | {"win": "#000000; exec evil"}}))
        self.refuse("not a valid world", engine.apply, "bad")
        self.assertEqual(os.readlink(self.home / "current"), before)

    def test_folder_icons_follow_the_world(self):
        places = self.tmp / "data/icons/Papirus/48x48/places"
        places.mkdir(parents=True)
        (places / "folder-blue.svg").write_text('<svg><path style="fill:#4877b1"/><path style="fill:#5294E2"/></svg>')
        (places / "folder-bluegrey.svg").write_text('<svg fill="#607d8b"/>')
        (places / "folder.svg").symlink_to("folder-blue.svg")
        (places / "inode-directory.svg").symlink_to("folder.svg")
        (places / "network.svg").write_text("<svg/>")
        os.environ["XDG_DATA_DIRS"] = f"{self.tmp}/nothing:{self.tmp}/data"
        icons = engine.apply("ink")[0] / "icons"
        self.assertIn("Directories=48x48/places\n", (icons / "index.theme").read_text())
        self.assertEqual({f.name for f in (icons / "48x48/places").iterdir()}, {"folder-blue.svg", "folder.svg", "inode-directory.svg"})
        svg = (icons / "48x48/places/inode-directory.svg").read_text()
        self.assertIn(outputs.folder_colours(INK)["#5294e2"], svg)
        self.assertNotRegex(svg.lower(), "#5294e2|#4877b1")
        os.environ["XDG_DATA_DIRS"] = str(self.tmp / "nothing")   # no Papirus: today's folders stay
        self.assertIn("Directories=\n", (engine.apply("ink")[0] / "icons/index.theme").read_text())

    def test_folder_colours(self):
        hue = {}
        for w in [INK, *RECIPES]:
            c = outputs.folder_colours(w)
            with self.subTest(w["id"]):
                self.assertGreaterEqual(contrast(c["#5294e2"], w["colors"]["win"]), 2.4 if colours(w)["dark"] else 3)
            hue[w["id"]] = c["#5294e2"]
        self.assertEqual(len(set(hue.values())), 7)

    def test_icon_theme_name(self):
        for now, linked, want in (("Papirus-Dark", True, "os-rise"), ("os-rise", True, "os-rise-b"), ("os-rise-b", True, "os-rise"),
                                  ("Papirus-Dark", False, "Papirus-Light"), ("Adwaita", True, None)):
            self.assertEqual(engine.icon_theme(now, linked, "light", True), want)
        self.assertEqual(engine.icon_theme("Papirus-Dark", True, "dark", False), "os-rise")   # login puts Papirus back
        self.assertIsNone(engine.icon_theme("os-rise", True, "dark", False))

    def test_without_pillow(self):
        r = subprocess.run([sys.executable, "-c", "import sys; sys.modules['PIL'] = None; sys.argv[0] = 'x'; sys.path.insert(0, sys.argv[1]); import os_rise_theme as t; t.main(['apply', 'ink'])",
                            str(SHELL / "services/themes")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Pillow", r.stderr)
        self.assertIn("background_opacity 1\n", (self.home / "current/kitty.conf").read_text())

    def test_use_keeps_the_owners_other_settings(self):
        self.home.mkdir(parents=True)
        s = self.home / "settings.json"
        s.write_text('{"version": 1, "modules": {"bar": {"variant": "rails"}, "world": {"enabled": true}}}')
        engine.choose("ink")
        self.assertEqual(json.loads(s.read_text()), {"version": 1, "modules": {"bar": {"variant": "rails"}, "world": {"enabled": True, "options": {"current": "ink", "picture": 0}}}})
        s.write_text("{broken")
        self.refuse("not valid JSON", engine.choose, "ink")
        self.assertEqual(s.read_text(), "{broken")

    def test_foreign_kitty_sockets_are_left_alone(self):
        import socket
        engine.apply("ink")
        os.environ["WAYLAND_DISPLAY"] = "wayland-none"
        child = subprocess.Popen(["sleep", "20"], env=os.environ | {"WAYLAND_DISPLAY": "wayland-other"})
        self.addCleanup(lambda: (child.kill(), child.wait()))
        s = socket.socket(socket.AF_UNIX)
        self.addCleanup(s.close)
        s.bind(str(self.tmp / f"kitty-{child.pid}"))
        s.listen()
        s.settimeout(.2)
        self.assertEqual(engine.reload_kitty(str(self.tmp / "kitty")), 0)
        with self.assertRaises(TimeoutError):
            s.accept()


class Packs(Case):
    def pack(self, change=None, files=None, name="p.osrise", world=None):
        """A good pack named `night`, then spoiled."""
        w = json.loads(json.dumps(INK)) | {"id": "night", "name": "Night"} | (world or {})
        src = SHELL / "worlds/ink"
        data = {"world.json": json.dumps(w).encode(), **{p[k]: (src / p[k]).read_bytes() for p in pictures(INK) for k in ("image", "depth", "glass")}} | (files or {})
        out = self.tmp / name
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for n, d in data.items():
                if d is not None:
                    z.writestr(n, d)
            if change:
                change(z)
        return out

    def untouched(self):
        self.assertFalse((self.worlds / "index.json").exists())
        self.assertEqual([p.name for p in self.worlds.iterdir() if p.name != ".theme-lock"] if self.worlds.exists() else [], [])
        self.assertEqual({p.name for p in self.tmp.iterdir()} - {"worlds", "home", "config"}, {"p.osrise"})

    def test_round_trip(self):
        self.assertEqual(packs.install(self.pack())["id"], "night")
        self.assertEqual(json.loads((self.worlds / "index.json").read_text()), ["night"])
        self.assertEqual(engine.world("night")[1]["name"], "Night")
        self.refuse("already installed", packs.install, self.pack())
        packs.install(self.pack(world={"name": "Night 2"}), replace=True)
        self.assertEqual(engine.world("night")[1]["name"], "Night 2")
        self.assertEqual(json.loads((self.worlds / "index.json").read_text()), ["night"])
        self.assertEqual(packs.export("night", self.tmp / "out.osrise", shareable=True), "")
        packs.load(self.tmp / "out.osrise")
        engine.apply("night")

    def test_ink_is_shareable(self):
        self.assertEqual(packs.export("ink", self.tmp / "ink.osrise", shareable=True), "")
        with zipfile.ZipFile(self.tmp / "ink.osrise") as z:
            self.assertIn("may be shared", z.read("licences.txt").decode())

    def test_personal_is_labelled_and_never_shareable(self):
        packs.install(self.pack(world={"personal": True}))
        self.refuse("can't be exported for sharing", packs.export, "night", self.tmp / "x.osrise", shareable=True)
        self.assertFalse((self.tmp / "x.osrise").exists())
        self.assertTrue(packs.export("night", self.tmp / "x.osrise"))
        with zipfile.ZipFile(self.tmp / "x.osrise") as z:
            self.assertEqual(z.comment.decode(), packs.PERSONAL)
            self.assertIn(packs.PERSONAL, z.read("licences.txt").decode())

    def test_font_without_a_source_is_not_shareable(self):
        fonts = {"title": "X", "read": "X", "files": ["x.ttf"]}
        packs.install(self.pack(world={"fonts": fonts}, files={"x.ttf": b"\0\1\0\0rest"}))
        self.refuse("x.ttf", packs.export, "night", self.tmp / "x.osrise", shareable=True)
        packs.install(self.pack(world={"fonts": fonts, "sources": {"x.ttf": "Google Fonts, OFL 1.1"}}, files={"x.ttf": b"\0\1\0\0rest"}), replace=True)
        self.assertEqual(packs.export("night", self.tmp / "x.osrise", shareable=True), "")

    def test_hostile_packs(self):
        def link(z):
            i = zipfile.ZipInfo("evil.txt")
            i.external_attr = (stat.S_IFLNK | 0o777) << 16
            z.writestr(i, "/etc/passwd")
        png = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 100000, 100000) + b"\x08\2\0\0\0"
        cases = [
            ("unsafe file name", {"files": {"../evil.txt": b"x"}}), ("unsafe file name", {"files": {"/tmp/evil.txt": b"x"}}), ("unsafe file name", {"files": {"a/b.txt": b"x"}}),
            ("unsafe file name", {"files": {"..\\evil.txt": b"x"}}), ("unsafe file name", {"files": {".hidden.txt": b"x"}}),
            ("link or special", {"change": link}), ("not allowed", {"files": {"run.sh": b"x"}}), ("not allowed", {"files": {"Main.qml": b"x"}}), ("not allowed", {"files": {"noext": b"x"}}), ("not allowed", {"files": {"a.svg": b"<svg/>"}}),
            ("same name", {"files": {"A.txt": b"x", "a.txt": b"y"}}), ("over 40 MB", {"files": {"bomb.txt": b"\0" * (41 * 10**6)}}), ("files", {"files": {f"f{i}.txt": b"" for i in range(201)}}),
            ("world.json is missing", {"files": {"world.json": None}}), ("not valid JSON", {"files": {"world.json": b"{"}}), ("not valid JSON", {"files": {"world.json": b"[" * 60000}}), ("too big", {"files": {"world.json": b" " * 70000}}),
            ("shinobi.jpg is missing", {"files": {"shinobi.jpg": None}}), ("not a real picture", {"files": {"shinobi.jpg": b"MZ evil"}}), ("8192", {"files": {"big.png": png}}), ("not a real font", {"files": {"f.ttf": b"evil"}}), ("not a real sound", {"files": {"s.wav": b"evil"}}),
            ("plain text", {"files": {"n.txt": b"\xff\xfe"}}), ("plain text", {"world": {"name": "<img src='http://x/y'>"}}), ("plain text", {"world": {"author": "a\ninclude evil"}}), ("built-in", {"world": {"id": "ink"}}), ("id must", {"world": {"id": "../x"}}),
            ("personal must", {"world": {"personal": "no"}}), ("hard to read", {"world": {"colors": INK["colors"] | {"winFg": "#222222"}}}), ("#rrggbb", {"world": {"colors": INK["colors"] | {"win": "#000000\n"}}}), ("not a JSON object", {"files": {"world.json": b"[]"}}),
        ]
        for reason, spoil in cases:
            with self.subTest(reason=reason, spoil=str(spoil)[:60]):
                self.refuse(reason, packs.install, self.pack(**spoil))
                self.untouched()

    def test_lying_and_damaged_zips(self):
        whole = self.pack().read_bytes()
        for spoiled in (b"", b"PK\5\6", whole[:len(whole) // 2], whole[:200] + b"\xff" * 400 + whole[600:]):
            (self.tmp / "p.osrise").write_bytes(spoiled)
            with self.assertRaises(engine.Problem):
                packs.install(self.tmp / "p.osrise")
            self.untouched()
        # A member that claims to be tiny but unpacks to 60 MB.
        p = self.pack(files={"zz.txt": b"a" * (60 * 10**6)})
        raw = p.read_bytes()
        p.write_bytes(raw.replace(struct.pack("<I", 60 * 10**6), struct.pack("<I", 10)))
        with self.assertRaises(engine.Problem):
            packs.install(p)
        self.untouched()

    def test_failure_while_installing_keeps_the_old_world(self):
        packs.install(self.pack())
        real, packs.write = packs.write, lambda *a: (_ for _ in ()).throw(OSError("disk full"))
        self.addCleanup(setattr, packs, "write", real)
        with self.assertRaises(OSError):
            packs.install(self.pack(world={"name": "Other"}), replace=True)
        self.assertEqual(engine.world("night")[1]["name"], "Night")
        self.assertEqual(sorted(p.name for p in self.worlds.iterdir()), [".theme-lock", "index.json", "night"])


class Links(Case):
    def setUp(self):
        super().setUp()
        engine.apply("ink")
        self.f = self.tmp / "settings.json"

    def test_vscode_keeps_everything_else_byte_for_byte(self):
        for text in ('{\n  // my note {\n  "editor.fontSize": 14, /* "x": */\n  "a": "}",\n}\n', "{}", "// top\n{ /* empty */ }\n", '{"a": 1}', '{\r\n  "a": 1\r\n}'):
            with self.subTest(text):
                self.f.write_bytes(text.encode())
                _, keep = links.link("vscode", self.f)
                self.assertEqual(keep.read_bytes().decode(), text)
                self.assertIn("workbench.colorCustomizations", self.f.read_text())
                if "//" not in text and "/*" not in text:
                    json.loads("\n".join(l for l in self.f.read_text().splitlines() if not l.startswith("  // os-rise")))
                engine.apply("ink", 1)
                self.assertEqual(links.refresh(), [])
                self.assertEqual(self.f.read_text().count("os-rise: begin"), 1)
                links.unlink("vscode", self.f)
                self.assertEqual(self.f.read_bytes().decode(), text)
                self.assertEqual(links.linked(), [])

    def test_vscode_refuses_what_it_could_break(self):
        mine = '{"workbench.colorCustomizations": {"a": "#fff"}}'
        self.f.write_text(mine)
        self.refuse("your own", links.link, "vscode", self.f)
        self.assertEqual(self.f.read_text(), mine)
        self.f.write_text("[1]")
        self.refuse("doesn't look like", links.link, "vscode", self.f)
        (self.tmp / "l.json").symlink_to(self.f)
        self.refuse("managed by Nix", links.link, "vscode", self.tmp / "l.json")
        self.assertEqual(links.linked(), [])

    def test_obsidian(self):
        vault = self.tmp / "vault"
        self.refuse("not an Obsidian vault", links.link, "obsidian", vault)
        (vault / ".obsidian").mkdir(parents=True)
        look = vault / ".obsidian/appearance.json"
        look.write_text('{"theme": "obsidian", "enabledCssSnippets": ["mine"]}')
        links.link("obsidian", vault)
        self.assertEqual(json.loads(look.read_text()), {"theme": "obsidian", "enabledCssSnippets": ["mine", "os-rise"]})
        self.assertTrue((vault / ".obsidian/snippets/os-rise.css").is_file())
        links.unlink("obsidian", vault)
        self.assertEqual(json.loads(look.read_text()), {"theme": "obsidian", "enabledCssSnippets": ["mine"]})
        self.assertFalse((vault / ".obsidian/snippets/os-rise.css").exists())

    def test_mpv(self):
        f = self.tmp / "mpv.conf"
        f.write_text("hwdec=vaapi\n")
        links.link("mpv", f)
        self.assertIn("current/mpv.conf", f.read_text())
        links.unlink("mpv", f)
        self.assertEqual(f.read_text(), "hwdec=vaapi\n")

    def test_a_lost_file_does_not_stop_the_others(self):
        self.f.write_text("{}")
        links.link("vscode", self.f)
        self.f.unlink()
        self.assertIn("gone", links.refresh()[0])


if __name__ == "__main__":
    unittest.main()
