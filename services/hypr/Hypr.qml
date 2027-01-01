pragma Singleton
import Quickshell
import Quickshell.Hyprland

Singleton { readonly property int focusedWorkspaceId: Hyprland.focusedWorkspace ? Hyprland.focusedWorkspace.id : 0 }
