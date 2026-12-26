#!/bin/sh
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
OUT=${1:-"$HERE/build/othello-v37.bin"}
mkdir -p "$(dirname -- "$OUT")"
command -v nasm >/dev/null 2>&1 || { echo "NASM is required." >&2; exit 1; }
nasm -f bin -o "$OUT" "$HERE/othello_movegen_v37.asm"
size=$(wc -c < "$OUT" | tr -d ' ')
[ "$size" = 30 ] || { echo "Expected 30 bytes, got $size" >&2; exit 1; }
printf 'Built %s (%s bytes). Entry offset: 8; direction table offset: 0.\n' "$OUT" "$size"
printf '%s\n' 'Inline fall-through fragment only; not a COM and not a callable routine.'
