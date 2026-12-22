#!/bin/sh
# Blocks git commands the owner never wants run by the assistant: pushing to main, and staging .env or data/.
# Reads the hook's JSON from stdin; exit code 2 blocks the command and shows the message.

input=$(cat)

is_push=$(printf '%s' "$input" | grep -Ec 'git push')
if [ "$is_push" -gt 0 ]; then
  names_main=$(printf '%s' "$input" | grep -Ec 'git push[^|;&]*[ :](main|master)([ "]|$)')
  branch=$(git branch --show-current 2>/dev/null)
  if [ "$names_main" -gt 0 ] || [ "$branch" = "main" ] || [ "$branch" = "master" ]; then
    echo "Blocked: never push to main. Push a dev branch, then open a pull request." >&2
    exit 2
  fi
fi

stages_secret=$(printf '%s' "$input" | grep -Ec 'git add[^|;&]*([ /]\.env([ "]|$)|[ /]data/)')
if [ "$stages_secret" -gt 0 ]; then
  echo "Blocked: .env and data/ hold secrets and personal recordings and are never committed." >&2
  exit 2
fi

exit 0
