//@ pragma UseQApplication
import QtQuick
import Quickshell
import "modules/wallpaper"
import "dock"

// The themes on their own: the living wallpaper and a small dock in the theme's shape. OS Rise uses the same Suit, Front and
// wallpaper under its bigger dock.
ShellRoot {
    Wallpaper {}
    Dock {}
}
