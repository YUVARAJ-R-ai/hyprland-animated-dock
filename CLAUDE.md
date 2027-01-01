# Rules for this repo

This is one part of OS Rise. OS Rise takes its newest version from GitHub (branch `main`), tests it, and only then uses it.

- Work here, never in the copy inside OS Rise: the next update would overwrite it, and OS Rise's check refuses it.
- Push to `main` only what works. Bigger work: a branch, merged when it is done.
- These paths are copied into OS Rise, so keep their names: `services/themes`, `worlds`, `core/Theme.qml`, `core/Worlds.qml`, `modules/wallpaper`, `modules/shape/Suit.qml`, `modules/shape/suit.js`, `modules/shape/Front.qml`, `modules/shape/shaders`, `tools/worlds`, `tools/art`, `tools/os-rise-theme`, `tests/test_themes.py`. If one must move, change `parts.json` in OS Rise too.
- Everything else here (guide, flake, stand-ins) stays here.
- Before a push: `python3 -m unittest discover -s tests`, then `./try ironman` on a hidden desktop.
- Never commit private things: fingerprint scans, film or game pictures, names, mail addresses, keys.
- Never run a test on the owner's real desktop. Use the repo `hidden-desktop`.
