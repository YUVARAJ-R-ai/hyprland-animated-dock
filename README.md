# Hyprland Animated Dock

A dock for Hyprland that puts itself together like a suit of armour, with moving wallpapers and a theme engine that recolours your apps to match. Made with [Quickshell](https://quickshell.org).

[![The dock puts itself together like armour](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-ironman.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-ironman-full.avif)

**[All themes, dark and light, in the gallery](https://github.com/YUVARAJ-R-ai/enma-hyprland/tree/gallery#worlds)**

## What it does

**The dock** is small at rest and shows the time. Click it or press a key, and it opens on your row of apps. Each theme has its own shape and its own way to open:

| | |
|---|---|
| [![Horns](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-loki-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-loki-full.avif)<br>**Horns** (Loki): green leaves and golden horns | [![Web](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-spiderman-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-spiderman-full.avif)<br>**Web** (Spider-Man): a web in the corners |
| [![Parchment](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-thrones-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-thrones-full.avif)<br>**Parchment** (Game of Thrones): a scroll with a wax seal | [![Poster](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-onepiece-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-onepiece-full.avif)<br>**Poster** (One Piece): a wanted poster |
| [![Wash](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-sekiro-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-sekiro-full.avif)<br>**Wash** (Sekiro): a brush of dark water | [![Ink](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-ink-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/dock-ink-full.avif)<br>**Ink** (Ink): torn paper |

In the films the dock is the larger one from [Enma](https://github.com/YUVARAJ-R-ai/enma-hyprland), with pages for music, desktops and more. The dock in this repo has the same shapes and movements, with your row of apps inside.

**The wallpaper** moves a little when you switch workspaces. Changing the theme plays that theme's own transition: a web spins over the screen, the old picture burns away, or ink washes it out.

| | |
|---|---|
| [![A web spins over the screen](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-spiderman-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-spiderman-full.avif) | [![The old picture burns away](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-thrones-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-thrones-full.avif) |
| [![The new picture is put together](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-ironman-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-ironman-full.avif) | [![A wave rolls over it](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-onepiece-small.avif)](https://raw.githubusercontent.com/YUVARAJ-R-ai/enma-hyprland/gallery/films/change-onepiece-full.avif) |

**The theme engine** writes the same colours for kitty, GTK 3 and 4, Qt, KDE apps, VS Code, Obsidian, Neovim, btop, cava, mpv, Walker, yazi, Luciole and folder icons.

## What you need

- Hyprland 0.52 or newer. Tested only on 0.52.1, with AMD graphics and a 1920x1200 screen.
- Quickshell 0.2.1. The Nix package brings it along.
- Python 3 for the theme engine, and Pillow for blurred glass.

## Try it, without changing anything

```bash
git clone https://github.com/YUVARAJ-R-ai/hyprland-animated-dock && cd hyprland-animated-dock
./try ironman        # needs `qs` (Quickshell); ./try alone lists the themes
```

It uses temporary settings. Stop it with Ctrl+C.

## Install

```bash
nix run github:YUVARAJ-R-ai/hyprland-animated-dock                               # dock and wallpaper
nix run github:YUVARAJ-R-ai/hyprland-animated-dock#os-rise-theme -- use ink      # switch the theme
```

Without Nix: `qs -p /path/to/hyprland-animated-dock` and `tools/os-rise-theme use ink`.

In `hyprland.conf`:

```ini
exec-once = nix run github:YUVARAJ-R-ai/hyprland-animated-dock
bind = SUPER, D, global, hyprland-animated-dock:toggle
```

Your row of apps is in `~/.config/os-rise/settings.json`:

```json
{ "modules": { "dock": { "options": { "apps": ["kitty", "firefox", "thunar", "code", "spotify"] } } } }
```

## The theme command

| Command | What it does |
|---|---|
| `os-rise-theme list` | shows the themes you have |
| `os-rise-theme use <id>` | switches the dock, the wallpaper and every app |
| `os-rise-theme apply <id>` | only writes the app files to `~/.config/os-rise/current` |
| `os-rise-theme link vscode <path>` | lets VS Code, Obsidian or mpv follow (keeps a backup) |
| `os-rise-theme unlink vscode <path>` | takes that out again |
| `os-rise-theme export <id> <file.osrise>` | packs a theme into one file |
| `os-rise-theme install <file.osrise>` | adds a packed theme |
| `os-rise-theme check <pack or folder>` | looks for mistakes, such as text that is hard to read |

`use` writes colour files for your apps, so look at `~/.config/os-rise/current` first if you want to know what it makes.

## Make your own theme

A theme is a folder in `~/.local/share/os-rise/worlds/` with a `world.json` (colours, fonts, corners, shape, transition) and pictures. Start from a file in `tools/worlds/recipes/`. Then run `os-rise-theme check` on the folder.

Shapes: `suit`, `plates`, `web`, `parchment`, `poster`, `wash`, `ink`. Transitions: `assemble`, `drawn`, `web`, `burn`, `wave`, `cuts`, `wash`.

## Pictures and names

The theme **ink** comes with its pictures, which were made for it. The pictures of the other themes are in the [gallery](https://github.com/YUVARAJ-R-ai/enma-hyprland/tree/gallery#get-the-wallpapers), with the commands that add them; without them those themes only have their colours and shapes.

The other wallpapers were found on Pinterest. Several look AI-made, one is a scene from the series, and two carry a mark ("ARTVERSE" on Spider-Man, "The Shadows" on Sekiro); more about their makers isn't known. They show characters that belong to their owners. This is fan work: nobody there approved it or has anything to do with it, and the licence below does not cover those wallpapers. Is one yours? [Open an issue](https://github.com/YUVARAJ-R-ai/enma-hyprland/issues) and it gets your name or goes away.

## How it works

- `modules/shape/Suit.qml` and `suit.js` move the metal plates; `Front.qml` draws the one-piece shapes. Both use shaders in `modules/shape/shaders/`.
- `modules/wallpaper/` holds the wallpaper and its transitions.
- `services/themes/` is the engine, in plain Python. `outputs.py` has one function for each app.
- `dock/Dock.qml` is the small dock of this repo. Enma uses the same shapes under a much bigger one.
- Tests: `python3 -m unittest discover -s tests`.

## Part of Enma

This is one part of [Enma](https://github.com/YUVARAJ-R-ai/enma-hyprland), a complete Hyprland desktop. Enma takes new versions from here once its own tests pass. Its other parts: [lock screen](https://github.com/YUVARAJ-R-ai/hyprland-horror-lockscreen), [desktop control for AI agents](https://github.com/YUVARAJ-R-ai/hyprland-computer-use), [invisible desktop for tests](https://github.com/YUVARAJ-R-ai/headless-hyprland), [fingerprint driver](https://github.com/YUVARAJ-R-ai/elan-04f3-0903-linux-driver).

## Licence

[MIT](LICENSE): use it, change it and build on it. Keep the copyright notice.
