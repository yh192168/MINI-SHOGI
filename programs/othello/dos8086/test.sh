#!/bin/sh
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -gt 0 ]; then
    TMP=$1
    mkdir -p "$TMP"
else
    TMP=${TMPDIR:-/tmp}/othello-v24-test-$
    mkdir -p "$TMP"
    trap 'rm -rf "$TMP"' EXIT HUP INT TERM
fi

command -v nasm >/dev/null 2>&1 || {
    printf '%s\n' "NASM is required." >&2
    exit 1
}
command -v python3 >/dev/null 2>&1 || {
    printf '%s\n' "Python 3 is required for the standard-library-only verifier." >&2
    exit 1
}

nasm -f bin -o "$TMP/v24.com" "$HERE/othello_movegen_v24.asm"
nasm -Ox -f bin -o "$TMP/v24-ox.com" "$HERE/othello_movegen_v24.asm"
cmp "$TMP/v24.com" "$TMP/v24-ox.com"
python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v24.com"
python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v24-ox.com"

printf 'NASM default and -Ox outputs are byte-identical.\n'
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$TMP/v24.com"
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$TMP/v24.com"
fi
