#!/bin/sh
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
OUT=${1:-"$HERE/build/othello-v35-preloaded-direction.bin"}
OUT_DIR=$(dirname -- "$OUT")
mkdir -p "$OUT_DIR"

command -v nasm >/dev/null 2>&1 || {
    printf '%s\n' "NASM is required. No C compiler or linker is needed." >&2
    exit 1
}

nasm -f bin -o "$OUT" "$HERE/othello_movegen_v35.asm"
SIZE=$(wc -c < "$OUT" | tr -d '[:space:]')
if [ "$SIZE" != 39 ]; then
    printf '%s\n' "Unexpected v35 payload size: $SIZE bytes (expected 39)" >&2
    exit 1
fi

printf 'Othello v35 caller-prepared payload: %s bytes\n' "$SIZE"
printf '%s\n' "Not a standalone COM: the caller must preload SI with the embedded directions table address."
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$OUT"
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$OUT"
fi
printf 'Output: %s\n' "$OUT"
