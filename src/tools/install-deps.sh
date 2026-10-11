#!/usr/bin/env bash
# Install the packages that build and check the thesis (Debian or Ubuntu).
# The CI and release workflows use this script. Agents can use it in a new container.
# Usage: sudo bash src/tools/install-deps.sh   (as root: bash src/tools/install-deps.sh)
set -euo pipefail

# --no-install-recommends keeps the download small, so this list must name every package
# that the build reads files from. texlive-fonts-recommended has pzdr (ZapfDingbats),
# which hyperref loads under XeLaTeX.

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends \
  make python3 latexmk biber \
  texlive-xetex texlive-latex-extra texlive-fonts-extra texlive-fonts-recommended \
  texlive-bibtex-extra texlive-lang-german texlive-plain-generic
