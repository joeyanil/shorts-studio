#!/bin/sh
# [shorts-studio] Drop-in replacement for get_fonts.sh when github.com/google/fonts is blocked (sandbox: 403).
# usage: get_fonts_npm.sh <film folder>     Fetches the same three variable fonts (SIL OFL) from npm (@fontsource-variable)
# into <film folder>/fonts under the file names the engine expects (Archivo.ttf, JetBrainsMono.ttf, InstrumentSans.ttf).
# The files are latin-subset WOFF2 data under .ttf names: Chrome reads fonts by content, so the @font-face rules work unchanged.
set -e
[ -n "$1" ] || { sed -n 2,5p "$0"; exit 1; }
DIR="$1/fonts"; mkdir -p "$DIR"; DIR=$(cd "$DIR" && pwd); T=$(mktemp -d); cd "$T"; npm init -y >/dev/null 2>&1
npm i @fontsource-variable/archivo @fontsource-variable/jetbrains-mono @fontsource-variable/instrument-sans --no-audit --no-fund >/dev/null 2>&1
N=node_modules/@fontsource-variable
cp $N/archivo/files/archivo-latin-standard-normal.woff2 "$DIR/Archivo.ttf"
cp $N/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2 "$DIR/JetBrainsMono.ttf"
cp $N/instrument-sans/files/instrument-sans-latin-standard-normal.woff2 "$DIR/InstrumentSans.ttf"
for p in archivo jetbrains-mono instrument-sans; do cp $N/$p/LICENSE "$DIR/OFL-$p.txt" 2>/dev/null || true; done
rm -rf "$T"; echo "fonts ready in $DIR"
