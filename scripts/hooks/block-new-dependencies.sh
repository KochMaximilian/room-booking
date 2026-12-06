#!/usr/bin/env bash
# preToolUse hook: stop agents from installing new packages on their own.
# Installing from requirements.txt is allowed; anything else is denied.
# Reads the hook payload (JSON) on stdin, prints a decision (JSON) on stdout.

payload="$(cat)"

if printf '%s' "$payload" | grep -Eq '(pip3?|python3? -m pip|uv pip) install|uv add|poetry add'; then
  if printf '%s' "$payload" | grep -Eq 'install -r requirements\.txt'; then
    exit 0
  fi
  printf '%s\n' '{"permissionDecision": "deny", "permissionDecisionReason": "New dependencies need a human decision. Use what is in requirements.txt, or stop and ask."}'
  exit 0
fi

exit 0
