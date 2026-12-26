#!/bin/sh
set -eu

HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
if [ "$#" -gt 0 ]; then
    TMP=$1
    mkdir -p "$TMP"
else
    TMP=$(mktemp -d "${TMPDIR:-/tmp}/othello-com-test.XXXXXX")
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

# Keep v24 as the reproducible 54-byte baseline and test v25 against the
# identical caller contract and independent rules oracle.
for version in 24 25 26; do
    nasm -f bin -o "$TMP/v$version.com" "$HERE/othello_movegen_v$version.asm"
    nasm -Ox -f bin -o "$TMP/v$version-ox.com" "$HERE/othello_movegen_v$version.asm"
    cmp "$TMP/v$version.com" "$TMP/v$version-ox.com"
    case "$version" in
        24) expected=54 ;;
        25) expected=52 ;;
        26) expected=51 ;;
    esac
    python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version.com" "$expected"
    python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version-ox.com" "$expected"
done

printf '%s\n' 'NASM default and -Ox outputs are byte-identical for v24, v25, and v26.'
if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$TMP"/v24.com "$TMP"/v25.com "$TMP"/v26.com
elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$TMP"/v24.com "$TMP"/v25.com "$TMP"/v26.com
fi
