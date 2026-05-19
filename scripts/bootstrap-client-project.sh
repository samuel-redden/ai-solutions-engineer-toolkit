#!/usr/bin/env bash
# Scaffold a new client engagement from the engagement template.
# Usage: bash scripts/bootstrap-client-project.sh <client-name> [target-dir]
#
# Creates a fresh project directory pre-populated from
# templates/new-client-engagement/, so a new engagement starts from the
# codified playbook instead of a blank folder.
set -euo pipefail

CLIENT="${1:-}"
if [[ -z "$CLIENT" ]]; then
  echo "Usage: $0 <client-name> [target-dir]" >&2
  exit 1
fi

# Normalize the client name to a safe directory slug.
SLUG=$(echo "$CLIENT" | tr '[:upper:] ' '[:lower:]-' | tr -cd 'a-z0-9-')
TARGET="${2:-../client-$SLUG}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if [[ -e "$TARGET" ]]; then
  echo "ERROR: $TARGET already exists." >&2
  exit 1
fi

echo "==> Scaffolding engagement for '$CLIENT' at $TARGET"
cp -r "$REPO_ROOT/templates/new-client-engagement" "$TARGET"

# Stamp the client name into the scaffold's README placeholder.
if [[ -f "$TARGET/README.md" ]]; then
  sed -i.bak "s/{{CLIENT}}/$CLIENT/g" "$TARGET/README.md" && rm -f "$TARGET/README.md.bak"
fi

cp "$REPO_ROOT/.env.example" "$TARGET/.env.example"

echo "==> Initializing git repository"
git -C "$TARGET" init -q

cat <<EOF

Done. Next steps:
  cd $TARGET
  cp .env.example .env        # fill in client-scoped credentials
  # Work through docs/playbooks/discovery.md in the main repo.

Reminder: this is a CLIENT repo. Nothing here is committed back to the
ai-solutions-engineering repo. Extract reusable, client-agnostic work
deliberately, after the engagement.
EOF
