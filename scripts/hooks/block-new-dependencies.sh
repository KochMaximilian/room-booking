#!/usr/bin/env bash
# preToolUse hook: stop agents from installing new packages on their own.
# Blocks package-install tools (for example installPythonPackage) and
# install commands. Installing from requirements.txt is allowed, but only if
# requirements.txt is unchanged since the last commit.
# Reads the hook payload (JSON) on stdin, prints a decision (JSON) on stdout.

payload="$(cat)"
repo_root="$(cd "$(dirname "$0")/../.." && pwd)"

deny() {
  printf '{"permissionDecision": "deny", "permissionDecisionReason": "%s"}\n' "$1"
  exit 0
}

if printf '%s' "$payload" | grep -Eq '"toolName" *: *"[^"]*[Ii]nstall[^"]*[Pp]ackage'; then
  deny "New dependencies need a human decision. Use what is in requirements.txt, or stop and ask."
fi

install_cmd='(pip[0-9.]*|uv pip)[\\"'"'"', ]+install|uv add|poetry add'
if printf '%s' "$payload" | grep -Eq "$install_cmd"; then
  if printf '%s' "$payload" | grep -Eq 'install -r requirements\.txt'; then
    if git -C "$repo_root" diff --quiet HEAD -- requirements.txt; then
      exit 0
    fi
    deny "requirements.txt was changed. New dependencies need a human decision: stop and ask."
  fi
  deny "New dependencies need a human decision. Use what is in requirements.txt, or stop and ask."
fi

exit 0
