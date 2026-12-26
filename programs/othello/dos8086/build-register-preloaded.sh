#!/bin/sh
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
OUT=${1:-"$HERE/build/othello-v36-register-preloaded.bin"}
OUT_DIR=$(dirname -- "$OUT")
mkdir -p "$OUT_DIR"

command -v nasm >/dev/null 2>&1 || {
    printf '%s\n' "NASM is required. No C compiler or linker is needed." >&2
    exit 1
}

nasm -f bin -o "$OUT" "$HERE/othello_movegen_v36.asm"
SIZE=$(wc -c < "$OUT" | tr -d '[:space:]')
if [ "$SIZE" != 31 ]; then
    printf '%s\n' "Unexpected v36 payload size: $SIZE bytes (expected 31)" >&2
    exit 1
fi

printf 'Othello v36 caller-preloaded register payload: %s bytes\n' "$SIZE"
printf '%s\n' "Required entry state: AL=1, CX=100, DI=1000h, SI=direction table; ES=DS, DF=0."
printf '%s\n' "Not a standalone COM executable; the caller prepares all listed registers."
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$OUT"
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$OUT"
fi
printf 'Output: %s\n' "$OUT"
