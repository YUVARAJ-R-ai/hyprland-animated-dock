# Rules for this repo

This is one part of Enma, the desktop in the folder `My_os_rise` (in its code it is still called OS Rise). Enma takes its newest version from GitHub (branch `main`), tests it, and only then uses it.

- Work here, never in the copy inside Enma: the next update would overwrite it, and Enma's check refuses it.
- Push to `main` only what works. Bigger work: a branch, merged when it is done.
- These paths are copied into Enma, so keep their names: `services/themes`, `worlds`, `core/Theme.qml`, `core/Worlds.qml`, `modules/wallpaper`, `modules/shape/Suit.qml`, `modules/shape/suit.js`, `modules/shape/Front.qml`, `modules/shape/shaders`, `tools/worlds`, `tools/art`, `tools/os-rise-theme`, `tests/test_themes.py`. If one must move, change `parts.json` in Enma too.
- Everything else here (guide, flake, stand-ins) stays here.
- Before a push: `python3 -m unittest discover -s tests`, then `./try ironman` on a hidden desktop.
- Never commit private things: fingerprint scans, names, mail addresses, keys. The wallpapers are public since 2 January 2027, but live in the branch `gallery` of Enma, not here.
- Never run a test on the owner's real desktop. Use the repo `headless-hyprland`.
