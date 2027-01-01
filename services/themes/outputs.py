"""World -> {file name: text} for every app. Apps include these files; nothing here touches an app's own settings."""
import colorsys
import os
import pathlib
import re

from palette import colours, mix, readable, rgb

MARKS = {"suit": "◉", "wash": "⚔", "parchment": "♜", "plates": "✦", "web": "✺", "poster": "☠", "ink": "●"}


def kitty(p, solid):
    a = p["ansi"]
    rows = [("foreground", p["fg"]), ("background", p["bg"]), ("cursor", p["accent"]), ("cursor_text_color", p["onAccent"]),
            ("selection_foreground", p["fg"]), ("selection_background", p["sel"]), ("url_color", p["agent"]),
            ("active_border_color", p["accent"]), ("inactive_border_color", p["line"]), ("bell_border_color", p["yellow"]),
            ("active_tab_foreground", p["accent"]), ("active_tab_background", p["bg"]),
            ("inactive_tab_foreground", p["dim"]), ("inactive_tab_background", p["bg"]), ("tab_bar_background", "none"),
            ("mark1_foreground", p["bg"]), ("mark1_background", p["blue"]), ("mark2_foreground", p["bg"]), ("mark2_background", p["magenta"]),
            ("mark3_foreground", p["bg"]), ("mark3_background", p["cyan"])]
    rows += [(f"color{i}", c) for i, c in enumerate(a)]
    # Shades for terminal programs that want a ground, so they change live with the sixteen (yazi uses them).
    rows += [("color16", p["raised"]), ("color17", p["sel"]), ("color18", p["line"]), ("color19", p["accent"])]
    # Glass: the blurred wallpaper shows through (nix/module.nix lets Hyprland blur behind it). Open terminals change too.
    rows += [("background_opacity", solid), ("dynamic_background_opacity", "yes"), ("window_padding_width", "18 22"),
             ("cursor_shape", "beam"), ("tab_bar_style", "separator"), ("tab_separator", '""'), ("tab_bar_edge", "bottom"),
             ("tab_bar_margin_width", "0"), ("tab_bar_margin_height", "0 0"), ("tab_title_template", '"  {index}  {title}  "')]
    return "".join(f"{k} {v}\n" for k, v in rows)


def luciole(p):
    """Its colours.toml: Material names for the same few colours."""
    n = {"primary": p["accent"], "on_primary": p["onAccent"], "primary_container": p["sel"], "on_primary_container": p["fg"],
         "secondary": p["dim"], "on_secondary": p["bg"], "secondary_container": p["raised"], "on_secondary_container": p["fg"],
         "tertiary": p["agent"], "on_tertiary": p["bg"], "tertiary_container": p["sel"], "on_tertiary_container": p["fg"],
         "error": p["red"], "on_error": p["bg"], "error_container": p["raised"], "on_error_container": p["red"],
         "surface": p["bg"], "surface_container_low": p["surface"], "surface_container": p["surface"], "surface_container_high": p["raised"],
         "surface_container_highest": p["line"], "on_surface": p["fg"], "on_surface_variant": p["dim"], "outline_variant": p["line"],
         "hover": p["raised"], "on_hover": p["fg"], "shadow": "#000000", "scrim": "#000000"}
    return "[colors]\n" + "".join(f'{k} = "{v}"\n' for k, v in n.items())


def luciole_look(world, solid):
    return f"[browser]\nbackground_opacity = {solid:.2f}\ncorner_radius_scale = {min(world['radius'], 24) / 12:.2f}\n"


def yazi(p):   # terminal colours by number: open windows follow the world without a restart
    return '''[mgr]
cwd = { fg = "19", bold = true }
hovered = { bg = "17", bold = true }
preview_hovered = { bg = "16" }
find_keyword = { fg = "yellow", bold = true }
find_position = { fg = "magenta" }
marker_copied = { fg = "green", bg = "green" }
marker_cut = { fg = "red", bg = "red" }
marker_marked = { fg = "cyan", bg = "cyan" }
marker_selected = { fg = "yellow", bg = "yellow" }
count_copied = { fg = "black", bg = "green" }
count_cut = { fg = "black", bg = "red" }
count_selected = { fg = "black", bg = "yellow" }
border_style = { fg = "18" }

[tabs]
active = { fg = "black", bg = "19", bold = true }
inactive = { fg = "darkgray", bg = "16" }

[mode]
normal_main = { fg = "black", bg = "19", bold = true }
normal_alt = { fg = "19", bg = "16" }
select_main = { fg = "black", bg = "green", bold = true }
select_alt = { fg = "green", bg = "16" }
unset_main = { fg = "black", bg = "magenta", bold = true }
unset_alt = { fg = "magenta", bg = "16" }

[status]
perm_type = { fg = "blue" }
perm_read = { fg = "yellow" }
perm_write = { fg = "red" }
perm_exec = { fg = "green" }
perm_sep = { fg = "darkgray" }
progress_label = { fg = "white", bold = true }
progress_normal = { fg = "19", bg = "16" }
progress_error = { fg = "red", bg = "16" }

[pick]
border = { fg = "19" }
active = { fg = "19", bold = true }

[input]
border = { fg = "19" }
selected = { bg = "17" }

[cmp]
border = { fg = "19" }
active = { bg = "17" }

[tasks]
border = { fg = "19" }
hovered = { fg = "19", bold = true }

[which]
mask = { bg = "16" }
cand = { fg = "19" }
rest = { fg = "darkgray" }
desc = { fg = "white" }
separator_style = { fg = "18" }

[help]
on = { fg = "19" }
run = { fg = "cyan" }
hovered = { bg = "17", bold = true }
footer = { fg = "black", bg = "white" }

[filetype]
rules = [
  { mime = "image/*", fg = "yellow" },
  { mime = "{audio,video}/*", fg = "magenta" },
  { mime = "application/{zip,rar,7z*,tar,gzip,xz,zstd,bzip*,lzma,compress,archive,cpio,arj,xar,ms-cab*}", fg = "red" },
  { mime = "application/{pdf,doc,rtf}", fg = "cyan" },
  { name = "*/", fg = "19", bold = true },
]
'''


def btop(p):
    g, y, r, a = p["green"], p["yellow"], p["red"], p["accent"]
    keys = {"main_bg": p["bg"], "main_fg": p["fg"], "title": p["fg"], "hi_fg": a, "selected_bg": p["sel"], "selected_fg": p["fg"], "inactive_fg": p["dim"],
            "graph_text": p["dim"], "meter_bg": p["line"], "proc_misc": p["agent"], "cpu_box": a, "mem_box": p["line"], "net_box": p["line"], "proc_box": p["line"], "div_line": p["line"]}
    runs = {"temp": (g, y, r), "cpu": (mix(p["bg"], a, .6), a, p["fg"]), "free": (g, g, g), "cached": (p["cyan"],) * 3, "available": (y, y, y), "used": (a, y, r),
            "download": (p["blue"], p["blue"], p["cyan"]), "upload": (p["magenta"], p["magenta"], r), "process": (g, y, r)}
    for k, (s, m, e) in runs.items():
        keys |= {f"{k}_start": s, f"{k}_mid": m, f"{k}_end": e}
    return "".join(f'theme[{k}]="{v}"\n' for k, v in keys.items())


def cava(p):
    steps = [mix(mix(p["bg"], p["accent"], .6), p["accent"], i / 4) for i in range(5)] + [mix(p["accent"], p["fg"], i / 3) for i in (1, 2, 3)]
    return "[color]\n" + f"background = '{p['bg']}'\nforeground = '{p['accent']}'\ngradient = 1\n" + "".join(f"gradient_color_{i} = '{c}'\n" for i, c in enumerate(steps, 1))


def nvim(p):
    a = p["ansi"]
    groups = {
        "Normal": (p["fg"], p["bg"]), "NormalNC": (p["fg"], p["bg"]), "NormalFloat": (p["fg"], p["surface"]), "FloatBorder": (p["accent"], p["surface"]), "FloatTitle": (p["accent"], p["surface"]),
        "Cursor": (p["onAccent"], p["accent"]), "CursorLine": (None, p["surface"]), "CursorColumn": (None, p["surface"]), "ColorColumn": (None, p["surface"]), "CursorLineNr": (p["accent"], p["surface"], "bold"),
        "LineNr": (p["dim"], None), "SignColumn": (p["dim"], p["bg"]), "EndOfBuffer": (p["line"], None), "NonText": (p["line"], None), "Whitespace": (p["line"], None), "WinSeparator": (p["line"], None), "Folded": (p["dim"], p["surface"]),
        "Visual": (None, p["sel"]), "Search": (p["bg"], p["yellow"]), "IncSearch": (p["onAccent"], p["accent"]), "CurSearch": (p["onAccent"], p["accent"]), "MatchParen": (p["accent"], p["raised"], "bold"),
        "Pmenu": (p["fg"], p["surface"]), "PmenuSel": (p["fg"], p["sel"], "bold"), "PmenuSbar": (None, p["raised"]), "PmenuThumb": (None, p["line"]),
        "StatusLine": (p["fg"], p["raised"]), "StatusLineNC": (p["dim"], p["surface"]), "TabLine": (p["dim"], p["surface"]), "TabLineSel": (p["onAccent"], p["accent"], "bold"), "TabLineFill": (None, p["bg"]), "WinBar": (p["fg"], p["bg"]),
        "Comment": (p["dim"], None, "italic"), "Constant": (p["yellow"], None), "String": (p["green"], None), "Number": (p["magenta"], None), "Boolean": (p["magenta"], None), "Identifier": (p["fg"], None), "Function": (p["blue"], None),
        "Statement": (p["accent"], None), "Keyword": (p["accent"], None), "Operator": (p["dim"], None), "PreProc": (p["magenta"], None), "Type": (p["cyan"], None), "Special": (p["cyan"], None), "Delimiter": (p["dim"], None), "Title": (p["accent"], None, "bold"),
        "Directory": (p["accent"], None), "Error": (p["red"], None), "ErrorMsg": (p["red"], None), "WarningMsg": (p["yellow"], None), "MoreMsg": (p["green"], None), "Question": (p["accent"], None), "Todo": (p["bg"], p["yellow"], "bold"),
        "DiagnosticError": (p["red"], None), "DiagnosticWarn": (p["yellow"], None), "DiagnosticInfo": (p["blue"], None), "DiagnosticHint": (p["cyan"], None), "DiagnosticOk": (p["green"], None),
        "DiffAdd": (p["green"], p["surface"]), "DiffDelete": (p["red"], p["surface"]), "DiffChange": (None, p["surface"]), "DiffText": (p["yellow"], p["raised"]), "Added": (p["green"], None), "Removed": (p["red"], None), "Changed": (p["yellow"], None),
        "GitSignsAdd": (p["green"], None), "GitSignsChange": (p["yellow"], None), "GitSignsDelete": (p["red"], None), "@variable": (p["fg"], None), "NotifyBackground": (None, p["bg"]),
    }
    out = [f"-- Made by os-rise-theme.\nvim.o.background = '{'dark' if p['dark'] else 'light'}'\nvim.cmd('hi clear')\nvim.g.colors_name = 'os-rise'\nlocal h = vim.api.nvim_set_hl"]
    for name, (fg, bg, *style) in groups.items():
        parts = [f"{k} = '{v}'" for k, v in (("fg", fg), ("bg", bg)) if v] + [f"{s} = true" for s in style]
        out.append(f"h(0, '{name}', {{ {', '.join(parts)} }})")
    return "\n".join(out + [f"vim.g.terminal_color_{i} = '{c}'" for i, c in enumerate(a)]) + "\n"


def _gtk_names(p):
    shade = "rgba(0, 0, 0, 0.25)" if p["dark"] else "rgba(0, 0, 0, 0.09)"
    n = {}
    for k, c in (("accent", p["accent"]), ("destructive", p["red"]), ("success", p["green"]), ("warning", p["yellow"]), ("error", p["red"])):
        n |= {f"{k}_color": c, f"{k}_bg_color": c, f"{k}_fg_color": p["onAccent"] if k == "accent" else p["bg"]}
    for k, c in (("window", p["bg"]), ("view", p["bg"]), ("headerbar", p["surface"]), ("sidebar", p["surface"]), ("secondary_sidebar", p["surface"]), ("card", p["surface"]), ("dialog", p["surface"]), ("popover", p["surface"]), ("thumbnail", p["surface"])):
        n |= {f"{k}_bg_color": c, f"{k}_fg_color": p["fg"]}
    for k in ("headerbar", "sidebar", "secondary_sidebar"):
        n |= {f"{k}_border_color": p["line"], f"{k}_backdrop_color": p["bg"], f"{k}_shade_color": shade}
    n |= {"headerbar_darker_shade_color": shade, "card_shade_color": shade, "popover_shade_color": shade, "shade_color": shade, "scrollbar_outline_color": p["bg"]}
    # Names that plain GTK 3 themes use.
    n |= {"theme_bg_color": p["bg"], "theme_fg_color": p["fg"], "theme_base_color": p["bg"], "theme_text_color": p["fg"], "theme_selected_bg_color": p["accent"], "theme_selected_fg_color": p["onAccent"], "borders": p["line"]}
    return "".join(f"@define-color {k} {v};\n" for k, v in n.items())


def gtk(p, world, version):
    r, small = min(world["radius"], 16), max(4, min(world["radius"], 16) * 2 // 3)
    css = _gtk_names(p) + f'''
button, entry, spinbutton, combobox button, scale trough, progressbar trough, progressbar progress {{ border-radius: {small}px; }}
button.circular, button.image-button.circular {{ border-radius: 9999px; }}
.linked:not(.vertical) > button:not(:first-child) {{ border-top-left-radius: 0; border-bottom-left-radius: 0; }}
.linked:not(.vertical) > button:not(:last-child) {{ border-top-right-radius: 0; border-bottom-right-radius: 0; }}
menu, popover > contents, .card, tooltip {{ border-radius: {r}px; }}
scrollbar slider {{ background-color: {mix(p["bg"], p["accent"], .55)}; border-radius: 99px; }}
scrollbar slider:hover {{ background-color: {p["accent"]}; }}
selection, *:selected > selection, textview text selection, entry selection {{ background-color: {p["sel"]}; color: {p["fg"]}; }}
'''
    if version == 3:
        css += f'''iconview:selected, .view:selected, treeview.view:selected, row:selected, .sidebar row:selected {{ background-color: {p["sel"]}; color: {p["fg"]}; }}
menuitem {{ border-radius: {small}px; }}
'''
    else:   # the newer names of the same colours
        css += f":root {{ --accent-bg-color: {p['accent']}; --accent-fg-color: {p['onAccent']}; --accent-color: {p['accent']}; }}\n"
    return css


def qtct(p):
    def argb(c):
        return "#ff" + c[1:]
    # The 21 roles in Qt's order: windowText button light midlight dark mid text brightText buttonText base window shadow
    # highlight highlightedText link linkVisited alternateBase noRole toolTipBase toolTipText placeholderText (+ accent in Qt 6.6).
    active = [p["fg"], p["surface"], p["line"], p["raised"], mix(p["bg"], "#000000", .4), p["line"], p["fg"], p["fg"], p["fg"], p["bg"], p["bg"], "#000000",
              p["accent"], p["onAccent"], p["agent"], p["magenta"], p["surface"], p["bg"], p["surface"], p["fg"], p["dim"]]
    off = list(active)
    for i in (0, 6, 8):
        off[i] = p["dim"]
    off[12], off[13] = p["raised"], p["dim"]
    def text(extra):
        return "[ColorScheme]\n" + "".join(f"{n}_colors={', '.join(argb(c) for c in cs + extra)}\n" for n, cs in (("active", active), ("disabled", off), ("inactive", active)))
    return text([]), text([p["accent"]])


def kde(p):   # Ark, Dolphin and other KDE programs ignore qt6ct's colours and read their own kind of file
    def group(bg, alt):
        keys = {"BackgroundNormal": bg, "BackgroundAlternate": alt, "ForegroundNormal": p["fg"], "ForegroundInactive": p["dim"], "ForegroundActive": p["accent"],
                "ForegroundLink": p["agent"], "ForegroundVisited": p["magenta"], "ForegroundNegative": p["red"], "ForegroundNeutral": p["yellow"], "ForegroundPositive": p["green"],
                "DecorationFocus": p["accent"], "DecorationHover": p["accent"]}
        return "".join(f"{k}={','.join(map(str, rgb(v)))}\n" for k, v in keys.items())
    parts = {"Window": group(p["bg"], p["surface"]), "View": group(p["bg"], p["surface"]), "Button": group(p["surface"], p["raised"]), "Header": group(p["surface"], p["bg"]), "Tooltip": group(p["surface"], p["raised"]),
             "Complementary": group(p["surface"], p["raised"]), "Selection": group(p["sel"], p["raised"])}
    return "[General]\nColorScheme=OSRise\nName=OS Rise\n" + "".join(f"\n[Colors:{k}]\n{v}" for k, v in parts.items())


def mpv(p):
    osc = {"background_color": p["bg"], "timecode_color": p["fg"], "title_color": p["fg"], "time_pos_color": p["fg"], "time_pos_outline_color": p["bg"], "buttons_color": p["accent"], "small_buttonsL_color": p["fg"],
           "small_buttonsR_color": p["fg"], "top_buttons_color": p["fg"], "held_element_color": p["dim"]}
    return (f"background-color='{p['bg']}'\nosd-color='{p['fg']}'\nosd-outline-color='{p['bg']}'\nosd-back-color='{p['surface']}'\nosd-bar-align-y=0.9\nosd-selected-color='{p['accent']}'\n"
            + "".join(f'script-opts-append="osc-{k}={v}"\n' for k, v in osc.items()))


def walker(p):
    r, g, b = rgb(p["bg"])
    keys = {"background": f"rgba({r}, {g}, {b}, 0.94)", "card_bg": p["surface"], "accent": p["sel"], "accent_text": p["accent"], "foreground": p["fg"], "subtext": p["dim"], "border_color": p["line"]}
    return "".join(f"@define-color {k} {v};\n" for k, v in keys.items()) + f"child:selected, child:hover, child:selected #label {{ color: {p['fg']}; }}\n"


def vscode(p):
    c = {}
    for v, keys in (
        (p["bg"], "editor.background terminal.background tab.activeBackground editorGroupHeader.tabsBackground activityBar.background breadcrumb.background notebook.editorBackground input.background dropdown.background"),
        (p["surface"], "sideBar.background titleBar.activeBackground titleBar.inactiveBackground statusBar.background statusBar.noFolderBackground panel.background tab.inactiveBackground editorWidget.background quickInput.background menu.background "
                       "sideBarSectionHeader.background editorHoverWidget.background editorSuggestWidget.background notifications.background editor.lineHighlightBackground statusBar.debuggingBackground"),
        (p["raised"], "list.hoverBackground tab.hoverBackground list.inactiveSelectionBackground"),
        (p["sel"], "editor.selectionBackground list.activeSelectionBackground list.focusBackground editorSuggestWidget.selectedBackground menu.selectionBackground terminal.selectionBackground quickInputList.focusBackground"),
        (p["fg"], "foreground editor.foreground sideBar.foreground titleBar.activeForeground statusBar.foreground statusBar.debuggingForeground tab.activeForeground list.activeSelectionForeground list.hoverForeground input.foreground menu.foreground "
                  "terminal.foreground activityBar.foreground dropdown.foreground editorWidget.foreground quickInput.foreground panelTitle.activeForeground sideBarTitle.foreground notifications.foreground"),
        (p["dim"], "editorLineNumber.foreground tab.inactiveForeground titleBar.inactiveForeground activityBar.inactiveForeground descriptionForeground panelTitle.inactiveForeground breadcrumb.foreground input.placeholderForeground"),
        (p["line"], "editorGroup.border panel.border sideBar.border tab.border editorIndentGuide.background1 widget.border input.border activityBar.border statusBar.border titleBar.border editorWhitespace.foreground"),
        (p["accent"], "focusBorder editorCursor.foreground terminalCursor.foreground button.background activityBarBadge.background badge.background tab.activeBorderTop activityBar.activeBorder progressBar.background editorLineNumber.activeForeground "
                      "textLink.foreground panelTitle.activeBorder list.highlightForeground"),
        (p["onAccent"], "button.foreground activityBarBadge.foreground badge.foreground"),
        (p["red"], "editorError.foreground errorForeground gitDecoration.deletedResourceForeground list.errorForeground"), (p["yellow"], "editorWarning.foreground gitDecoration.modifiedResourceForeground list.warningForeground"),
        (p["green"], "gitDecoration.untrackedResourceForeground gitDecoration.addedResourceForeground"),
    ):
        c |= {k: v for k in keys.split()}
    names = ("Black", "Red", "Green", "Yellow", "Blue", "Magenta", "Cyan", "White")
    c |= {f"terminal.ansi{b}{n}": p["ansi"][i + (8 if b else 0)] for b in ("", "Bright") for i, n in enumerate(names)}
    # Code colours too: a dark theme's pale text on a light world's page couldn't be read.
    rules = [("source,text,variable,meta,punctuation", p["fg"]), ("comment,punctuation.definition.comment", p["dim"]), ("string,markup.inline.raw", p["green"]), ("constant,constant.numeric,constant.language", p["magenta"]),
             ("keyword,storage,storage.type,keyword.control,variable.language", p["accent"]), ("keyword.operator", p["dim"]), ("entity.name.function,support.function,meta.function-call", p["blue"]),
             ("entity.name.type,entity.name.class,support.type,support.class,entity.other.inherited-class", p["cyan"]), ("entity.name.tag,markup.deleted,invalid", p["red"]), ("entity.other.attribute-name,markup.changed", p["yellow"]), ("markup.heading,markup.bold", p["accent"])]
    return {"workbench.colorCustomizations": c,
            "editor.tokenColorCustomizations": {"textMateRules": [{"scope": s.split(","), "settings": {"foreground": v}} for s, v in rules]},
            "editor.semanticTokenColorCustomizations": {"enabled": False}}


def obsidian(p, world):
    v = {"background-primary": p["bg"], "background-primary-alt": p["surface"], "background-secondary": p["surface"], "background-secondary-alt": p["raised"], "background-modifier-border": p["line"], "background-modifier-hover": p["raised"],
         "background-modifier-form-field": p["surface"], "text-normal": p["fg"], "text-muted": p["dim"], "text-faint": p["dim"], "text-accent": p["accent"], "text-accent-hover": p["fg"], "text-on-accent": p["onAccent"], "text-selection": p["sel"],
         "interactive-normal": p["raised"], "interactive-hover": p["line"], "interactive-accent": p["accent"], "interactive-accent-hover": p["accent"], "titlebar-background": p["surface"], "titlebar-background-focused": p["surface"],
         "code-background": p["surface"], "code-normal": p["green"], "link-external-color": p["agent"], "tag-color": p["accent"], "h1-color": p["accent"], "h2-color": p["accent"], "radius-m": f"{min(world['radius'], 16)}px"}
    v |= {f"color-{k}": p[k] for k in ("red", "green", "yellow", "blue", "cyan")}
    return "/* Made by os-rise-theme; it is replaced when the world changes. */\nbody.theme-dark, body.theme-light {\n" + "".join(f"  --{k}: {c};\n" for k, c in v.items()) + "}\n"


def folder_colours(world):
    """Papirus' three blues -> this world's: the panel's own colour, or the main button's where the panel is only black."""
    c = world["colors"]
    h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb(c["panel"])))
    if s < .3:
        h, l, s = colorsys.rgb_to_hls(*(v / 255 for v in rgb(c["hot"])))
    front = "#" + "".join(f"{round(v * 255):02x}" for v in colorsys.hls_to_rgb(h, max(l, .4), min(s, .68)))
    front = readable(front, [c["win"]], 2.4)
    return {"#5294e2": front, "#4877b1": mix(front, "#000000", .24), "#1d344f": mix(front, "#000000", .68)}


def folder_source():
    """Papirus' own folder, whose blue icons are recoloured; None when it isn't installed."""
    dirs = (os.environ.get("XDG_DATA_DIRS") or "/run/current-system/sw/share:/usr/local/share:/usr/share").split(":")
    return next((p for d in dirs if d and (p := pathlib.Path(d) / "icons/Papirus").is_dir()), None)


def folders(world, source, target):
    """Folder icons in the world's colour. -> their directories for index.theme"""
    new, done = folder_colours(world), []
    for size in ("22x22", "48x48", "64x64"):   # the rest are scaled from these
        places = source / size / "places"
        if not places.is_dir():
            continue
        out = target / size / "places"
        out.mkdir(parents=True)
        links = {e.name: os.readlink(e.path) if e.is_symlink() else "" for e in os.scandir(places)}   # thousands: resolving each took half a second
        for name in links:
            real = name
            for _ in range(8):
                real = links.get(real) or real
            if not re.match(r"(folder|user)-blue[-.].*svg\Z", real) or links.get(real) != "":
                continue
            if real != name:
                os.symlink(real, out / name)
            else:
                svg = (places / name).read_text(encoding="utf-8")
                (out / name).write_text(re.sub("#[0-9a-fA-F]{6}", lambda m: new.get(m[0].lower(), m[0]), svg), encoding="utf-8")
        done.append(f"{size}/places")
    return done


def index_theme(p, places):
    """Papirus draws its small icons for one kind of ground; programs get the right one through this."""
    text = f"[Icon Theme]\nName=OS Rise\nComment=Icons for this world\nInherits=Papirus-{'Dark' if p['dark'] else 'Light'},hicolor\nDirectories={','.join(places)}\n"
    for d in places:
        size, low, high = {"22x22/places": (22, 8, 31), "48x48/places": (48, 32, 55)}.get(d, (64, 56, 512))
        text += f"\n[{d}]\nContext=Places\nSize={size}\nMinSize={low}\nMaxSize={high}\nType=Scalable\n"
    return text


def files(world, solid):
    import json
    p = colours(world)
    qt5, qt6 = qtct(p)
    return {
        "kitty.conf": kitty(p, solid), "luciole/colors.toml": luciole(p), "luciole/config.toml": luciole_look(world, solid), "yazi/flavor.toml": yazi(p), "btop.theme": btop(p), "cava": cava(p), "nvim/colors/os-rise.lua": nvim(p),
        "gtk-3.0.css": gtk(p, world, 3), "gtk-4.0.css": gtk(p, world, 4), "qt5ct.conf": qt5, "qt6ct.conf": qt6, "OSRise.colors": kde(p), "mpv.conf": mpv(p), "walker.css": walker(p),
        "vscode.json": json.dumps(vscode(p), indent=2) + "\n", "obsidian.css": obsidian(p, world),
        "mark": MARKS[world["shape"]] + "\n", "mode": ("dark" if p["dark"] else "light") + "\n",
    }
