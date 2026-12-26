#!/usr/bin/env bash
set -euo pipefail

# Respect provisioned cloud tools. The evaluator also checks ~/.local/bin
# directly, so non-interactive shells need no startup-file edits.
ORCA_BIN="$HOME/.local/bin/orca-slicer"
NEED_ORCA=false
APT_PACKAGES=(libglu1-mesa)
if ! command -v ccx >/dev/null; then
  APT_PACKAGES+=(calculix-ccx libxft2)
fi
if [[ -z "${ORCASLICER_COMMAND:-}" && ! -x "$ORCA_BIN" ]] && ! command -v orca-slicer >/dev/null; then
  NEED_ORCA=true
  APT_PACKAGES+=(libwebkit2gtk-4.1-0)
fi
MISSING_PKGS=()
for pkg in "${APT_PACKAGES[@]}"; do
  if ! dpkg -s "$pkg" 2>/dev/null | grep -q '^Status: install ok installed$'; then
    MISSING_PKGS+=("$pkg")
  fi
done
if (( ${#MISSING_PKGS[@]} )); then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING_PKGS[@]}"
fi

# Official Ubuntu 24.04 release assets and their published SHA-256 digests.
# Extract in a private directory on the same filesystem, without FUSE.
if [[ "$NEED_ORCA" == true ]]; then
  BASE="$HOME/.local/opt/orcaslicer"
  mkdir -p "$BASE" "$HOME/.local/bin"
  case "$(uname -m)" in
    x86_64) suffix=""; sha=d12fb8c8eac1aecd2dfb6377acd48f994f8fa439ed5292fa532dd82880f029fd ;;
    aarch64) suffix=_aarch64; sha=e1a07275a25f176626c55a5df39e91bc4476d8c28ee4a3192ff758e29dd5c3ba ;;
    *) echo "No OrcaSlicer AppImage for this architecture. Set ORCASLICER_COMMAND." >&2; exit 1 ;;
  esac
  DIR="$BASE/2.4.2${suffix}"
  if [[ ! -x "$DIR/AppRun" ]]; then
    TMP_DIR="$(mktemp -d "$BASE/install.XXXXXXXX")"
    trap 'rm -rf "$TMP_DIR"' EXIT
    (
      cd "$TMP_DIR"
      curl -fsSL -o Orca.AppImage "https://github.com/OrcaSlicer/OrcaSlicer/releases/download/v2.4.2/OrcaSlicer_Linux_AppImage_Ubuntu2404${suffix}_V2.4.2.AppImage"
      echo "$sha  Orca.AppImage" | sha256sum --check
      chmod +x Orca.AppImage
      ./Orca.AppImage --appimage-extract >/dev/null
      test -x squashfs-root/AppRun
      mv -T squashfs-root "$DIR"
    )
  fi
  ln -sT "$DIR/AppRun" "$ORCA_BIN"
fi

uv sync --locked
