# The world's mark in a powerlevel10k prompt, and text on its coloured segments that reads in every world.
# Sourced after the owner's own prompt settings. Only colour numbers, so open terminals change live.
if (( $+functions[p10k] )); then
  _os_rise_mark() {
    local m
    { IFS= read -r m <"${XDG_CONFIG_HOME:-$HOME/.config}/os-rise/current/mark" } 2>/dev/null && typeset -g OS_RISE_MARK=$m
  }
  _os_rise_mark
  autoload -Uz add-zsh-hook && add-zsh-hook precmd _os_rise_mark
  typeset -g POWERLEVEL9K_OS_ICON_CONTENT_EXPANSION='${OS_RISE_MARK:-$P9K_CONTENT}'
  () {
    local k
    for k in ${(k)parameters[(I)POWERLEVEL9K_*_BACKGROUND]}; do
      [[ ${(P)k} == [1-7] ]] && typeset -g ${k%BACKGROUND}FOREGROUND=0
    done
    typeset -g POWERLEVEL9K_DIR_{SHORTENED,ANCHOR}_FOREGROUND=0
  }
fi
