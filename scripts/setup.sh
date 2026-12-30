#!/usr/bin/env bash
# Shared environment setup for the dev container, Cursor/Grok cloud agents, and CI.
# Any failed command exits immediately so install problems are visible.

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

need_cmd() {
  command -v "$1" >/dev/null 2>&1
}

as_root() {
  if [ "$(id -u)" -eq 0 ]; then
    "$@"
  elif need_cmd sudo; then
    sudo "$@"
  else
    echo "Need root privileges to run: $*" >&2
    exit 1
  fi
}

install_apt_packages() {
  local missing=()
  local pkg
  for pkg in "$@"; do
    if ! dpkg -s "$pkg" >/dev/null 2>&1; then
      missing+=("$pkg")
    fi
  done

  if [ "${#missing[@]}" -eq 0 ]; then
    return 0
  fi

  if ! need_cmd apt-get; then
    echo "Missing packages (${missing[*]}) and apt-get is not available." >&2
    exit 1
  fi

  as_root apt-get update
  as_root apt-get install -y --no-install-recommends "${missing[@]}"
}

install_system_tools() {
  local packages=()

  if ! need_cmd git; then
    packages+=(git)
  fi
  if ! need_cmd python3; then
    packages+=(python3)
  fi
  if ! python3 -c "import yaml" >/dev/null 2>&1; then
    packages+=(python3-yaml)
  fi

  if [ "${#packages[@]}" -gt 0 ]; then
    install_apt_packages ca-certificates "${packages[@]}"
  fi
}

install_system_tools

if ! need_cmd python3; then
  echo "Python 3 is required to validate this repository." >&2
  exit 1
fi

if ! python3 -c "import yaml" >/dev/null 2>&1; then
  echo "PyYAML is required to validate workflow templates." >&2
  exit 1
fi

echo "Setup complete: $(python3 --version) with PyYAML"
