#!/usr/bin/env bash
set -euo pipefail

# Strip non-interactive early-return guard from ~/.bashrc so non-interactive
# shells pick up PATH exports written below.
if [ -f "$HOME/.bashrc" ]; then
  sed -i '/case \$- in/,/esac/d' "$HOME/.bashrc" 2>/dev/null || true
fi

# System libraries for Gmsh, CalculiX (physical_analysis), and OrcaSlicer AppImage.
APT_PACKAGES=(
  calculix-ccx
  libxft2
  libglu1-mesa
  libwebkit2gtk-4.1-0
)
MISSING_PKGS=()
for pkg in "${APT_PACKAGES[@]}"; do
  if ! dpkg -s "$pkg" >/dev/null 2>&1; then
    MISSING_PKGS+=("$pkg")
  fi
done
if [ "${#MISSING_PKGS[@]}" -gt 0 ]; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends "${MISSING_PKGS[@]}"
fi

# OrcaSlicer 2.4.2 (extracted AppImage; avoids FUSE requirement in containers).
ORCA_VERSION="2.4.2"
ORCA_DIR="$HOME/.local/opt/orcaslicer/squashfs-root"
ORCA_APPIMAGE_URL="https://github.com/SoftFever/OrcaSlicer/releases/download/v${ORCA_VERSION}/OrcaSlicer_Linux_AppImage_Ubuntu2404_V${ORCA_VERSION}.AppImage"
mkdir -p "$HOME/.local/opt/orcaslicer" "$HOME/.local/bin"

if [ ! -x "$ORCA_DIR/AppRun" ]; then
  TMP_DIR="$(mktemp -d)"
  trap 'rm -rf "$TMP_DIR"' EXIT
  curl -fsSL -o "$TMP_DIR/OrcaSlicer.AppImage" "$ORCA_APPIMAGE_URL"
  chmod +x "$TMP_DIR/OrcaSlicer.AppImage"
  (cd "$TMP_DIR" && ./OrcaSlicer.AppImage --appimage-extract >/dev/null)
  rm -rf "$ORCA_DIR"
  mv "$TMP_DIR/squashfs-root" "$ORCA_DIR"
fi

ln -sfn "$ORCA_DIR/AppRun" "$HOME/.local/bin/orca-slicer"
if [ -f "$HOME/.bashrc" ]; then
  grep -qxF 'export PATH="$HOME/.local/bin:$PATH"' "$HOME/.bashrc" || echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
fi
export PATH="$HOME/.local/bin:$PATH"

# Sync locked Python 3.14 environment (CadQuery, Gmsh, MuJoCo, SciPy, etc.).
uv sync --locked
