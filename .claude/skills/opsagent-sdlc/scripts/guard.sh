# Runs guard.py, but only when a rule could cover the command. Loaded by hooks/hooks.json before every shell command:
# starting Python takes 0.2 to 1.4 seconds on the developer's PC, this filter about 0.15.
# It is wider than the rules on purpose; guard.py decides. "gh" also matches github, so it covers every push to GitHub.
input=$(cat)
case $input in
  *[Gg][Hh]*) ;;
  *[Gg][Ii][Tt]*push* | *[Gg][Ii][Tt]*pull* | *[Gg][Ii][Tt]*--am* | *[Gg][Ii][Tt]*rebase* | *[Gg][Ii][Tt]*reset*) ;;
  *[Gg][Ii][Tt]*config*[Uu][Ss][Ee][Rr].*) ;;
  *[Gg][Ii][Tt]*filter-* | *[Gg][Ii][Tt]*[\$@]*) ;; # and a subcommand hidden in a variable
  *) exit 0 ;;
esac

# `python` first: on Windows, `python3` can be a shortcut to the Microsoft Store.
python=$(command -v python || command -v python3)
printf '%s' "$input" | "$python" -I "$CLAUDE_PLUGIN_ROOT/scripts/guard.py"
status=$?
case $status in
  0 | 2) exit $status ;;
esac
echo "Blocked by the opsagent-sdlc guard: it could not start (is Python installed?), and this command may need checking." >&2
exit 2
