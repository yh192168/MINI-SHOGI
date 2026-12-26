#!/bin/sh
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
OUT=${1:-"$HERE/build/othello-v30.com"}
OUT_DIR=$(dirname -- "$OUT")
mkdir -p "$OUT_DIR"

command -v nasm >/dev/null 2>&1 || {
    printf '%s\n' "NASM is required. No C compiler, linker, or DOS SDK is needed." >&2
    exit 1
}

nasm -f bin -o "$OUT" "$HERE/othello_movegen_v30.asm"
SIZE=$(wc -c < "$OUT" | tr -d '[:space:]')
if [ "$SIZE" != 47 ]; then
    printf '%s\n' "Unexpected v30 size: $SIZE bytes (expected 47)" >&2
    exit 1
fi

printf 'Othello DOS COM v30: %s bytes\n' "$SIZE"
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$OUT"
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$OUT"
fi
printf 'Output: %s\n' "$OUT"
