{
  description = "Themes for a whole Hyprland desktop, with a dock that assembles itself";
  inputs.nixpkgs.url = "github:nixos/nixpkgs/release-25.11";
  outputs = {
    self,
    nixpkgs,
  }: let
    pkgs = nixpkgs.legacyPackages.x86_64-linux;
  in {
    packages.x86_64-linux = {
      default = pkgs.writeShellScriptBin "hyprland-animated-dock" ''exec ${pkgs.quickshell}/bin/qs -p ${self} "$@"'';
      os-rise-theme = pkgs.writeShellScriptBin "os-rise-theme" ''exec ${pkgs.python3.withPackages (p: [p.pillow])}/bin/python3 ${self}/tools/os-rise-theme "$@"'';
    };
  };
}
