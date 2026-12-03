# Original MIT plugin; source-time effects are namespaced functions and one fpath entry.
# No downloads, credentials, HOME/profile changes or process execution at source time.
if (( $+functions[socialmediascraper] )); then
  if [[ -n ${_socialmediascraper_zsh_dir-} ]]; then
    return 0
  fi
  print -u2 -- 'socialmediascraper: existing function retained; plugin not loaded'
  return 1
fi

typeset -g _socialmediascraper_zsh_dir="${${(%):-%N}:A:h}"
if (( ! ${fpath[(Ie)${_socialmediascraper_zsh_dir}/completions]} )); then
  fpath=("${_socialmediascraper_zsh_dir}/completions" $fpath)
fi

socialmediascraper() {
  emulate -L zsh
  if (( ! $+commands[node] )); then
    print -u2 -- 'socialmediascraper: Node >=20 is required'
    return 127
  fi
  command node "${_socialmediascraper_zsh_dir}/lib/entry.cjs" "$@"
}

socialmediascraper_unload() {
  emulate -L zsh
  local item
  local -a retained
  for item in $fpath; do
    [[ $item == "${_socialmediascraper_zsh_dir}/completions" ]] || retained+=("$item")
  done
  fpath=("${retained[@]}")
  if (( $+parameters[_comps] )) && [[ ${_comps[socialmediascraper]-} == _socialmediascraper ]]; then
    unset '_comps[socialmediascraper]'
  fi
  unfunction socialmediascraper 2>/dev/null
  unfunction _socialmediascraper 2>/dev/null
  unset _socialmediascraper_zsh_dir
  unfunction socialmediascraper_unload 2>/dev/null
}

if (( $+functions[compdef] )); then
  autoload -Uz _socialmediascraper
  compdef _socialmediascraper socialmediascraper
fi
