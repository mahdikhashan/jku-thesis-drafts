#!/usr/bin/env bash
# Install the packages that build and check the thesis (Debian or Ubuntu).
# The CI and release workflows use this script. Agents can use it in a new container.
# Usage: sudo bash src/tools/install-deps.sh   (as root: bash src/tools/install-deps.sh)
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  make python3 latexmk biber \
  texlive-xetex texlive-latex-extra texlive-fonts-extra \
  texlive-bibtex-extra texlive-lang-german texlive-plain-generic
