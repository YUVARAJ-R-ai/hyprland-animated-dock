# Hyprland Animated Dock

One theme for the whole Hyprland desktop, and a dock that assembles itself like a suit of armour. Part of [Enma](https://github.com/YUVARAJ-R-ai/enma-hyprland).

- **The dock** has the theme's shape: red and gold metal plates that unfold from a reactor, horned leaves, ink, parchment, a web, a poster.
- **The wallpaper** moves a little with your desktops and changes with a transition of its own for each theme.
- **The engine** writes the same colours for kitty, GTK, Qt, KDE, VS Code, Obsidian, Neovim, btop, cava, mpv, Walker and more.

## Use it

```bash
./try ironman                          # look at one theme; changes nothing
nix run .                              # the dock and the wallpaper
nix run .#os-rise-theme -- use ink     # change the theme everywhere
```
Open the dock with a click, or with a key: `bind = SUPER, D, global, hyprland-animated-dock:toggle`. Your row of apps is in `~/.config/os-rise/settings.json` under `modules.dock.options.apps`.

## Pictures

Only the theme "ink" comes with pictures; they were made for it. The film and game themes here are colours, shapes and movement only: their pictures belong to others. Put your own in with `tools/worlds/build`. A theme can be packed with `os-rise-theme export`.

## Licence

Not chosen yet, so for now all rights are reserved.
