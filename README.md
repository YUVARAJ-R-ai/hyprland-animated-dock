# Hyprland Animated Dock

A dock for Hyprland that puts itself together like a suit of armour, with moving wallpapers and a theme engine that recolours your apps to match. Made with [Quickshell](https://quickshell.org).

![The dock in action: five themes and the changes between them](docs/media/dock.webp)

[Watch it sharper, as a video (27 seconds, no sound)](https://github.com/YUVARAJ-R-ai/hyprland-animated-dock/raw/main/docs/media/dock.mp4)

## What it does

**The dock** is small at rest and shows the time. Click it or press a key, and it opens on your row of apps. Each theme has its own shape and its own way to open:

| | |
|---|---|
| ![Armour](docs/media/suit.webp) Red and gold plates unfold around a reactor | ![Horns](docs/media/horns.webp) Green leaves and golden horns |
| ![Web](docs/media/web.webp) A web in the corners | ![Parchment](docs/media/parchment.webp) A scroll with a wax seal |

There are also ink, wash and poster shapes.

**The wallpaper** moves a little when you switch workspaces. Changing the theme plays that theme's own transition: a web spins over the screen, the old picture burns away, or ink washes it out.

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

Only the theme **ink** comes with pictures, which were made for it. The themes named after films, series and games are fan work: just colours, shapes and movement, with no pictures from them. They aren't connected to or approved by the owners of those names. The simple backgrounds in the pictures above were drawn for this page.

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
