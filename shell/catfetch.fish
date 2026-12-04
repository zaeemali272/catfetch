# Catfetch startup hook
# Only show on initial interactive terminal launch (not in subshells, editors, or file managers)
if status is-interactive
    if test -z "$NVIM" -a -z "$YAZI_LEVEL" -a -z "$RANGER_LEVEL" -a "$TERM" != "dumb"
        set -l current_tty (tty 2>/dev/null)
        if test -n "$current_tty" -a "$current_tty" != "not a tty"
            if test "$CATFETCH_TTY" != "$current_tty"
                set -gx CATFETCH_TTY "$current_tty"
                set -g CATFETCH_SHOWN 1
                if type -q catfetch
                    catfetch
                else if test -x ~/.local/bin/catfetch
                    ~/.local/bin/catfetch
                end
            end
        else if not set -q CATFETCH_SHOWN
            set -g CATFETCH_SHOWN 1
            if type -q catfetch
                catfetch
            else if test -x ~/.local/bin/catfetch
                ~/.local/bin/catfetch
            end
        end
    end
end
