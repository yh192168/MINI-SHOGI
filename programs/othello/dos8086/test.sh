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

# Compare historical full-contract images and two separately scoped fast paths.
for version in 24 25 26 27 28 29 30 31 32 33 34 35 36; do
    ext=com
    if [ "$version" = 35 ] || [ "$version" = 36 ]; then
        ext=bin
    fi
    image="$TMP/v$version.$ext"
    ox_image="$TMP/v$version-ox.$ext"
    nasm -f bin -o "$image" "$HERE/othello_movegen_v$version.asm"
    nasm -Ox -f bin -o "$ox_image" "$HERE/othello_movegen_v$version.asm"
    cmp "$image" "$ox_image"
    case "$version" in
        24) expected=54 ;;
        25) expected=52 ;;
        26) expected=52 ;;
        27) expected=51 ;;
        28) expected=50 ;;
        29) expected=49 ;;
        30) expected=47 ;;
        31) expected=47 ;;
        32) expected=45 ;;
        33) expected=42 ;;
        34) expected=42 ;;
        35) expected=39 ;;
        36) expected=31 ;;
    esac
    if [ "$version" = 32 ]; then
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$image" "$expected" legal-only
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$ox_image" "$expected" legal-only
    elif [ "$version" = 33 ] || [ "$version" = 34 ]; then
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version.com" "$expected" first-empty-legal
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version-ox.com" "$expected" first-empty-legal
    elif [ "$version" = 35 ]; then
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version.com" "$expected" first-empty-preloaded-direction
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version-ox.com" "$expected" first-empty-preloaded-direction
    elif [ "$version" = 36 ]; then
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version.com" "$expected" preloaded-first-empty-scan
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version-ox.com" "$expected" preloaded-first-empty-scan
    else
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version.com" "$expected"
        python3 "$HERE/../tests/dos8086_minimal_test.py" "$TMP/v$version-ox.com" "$expected"
    fi
done

printf '%s\n' 'NASM default and -Ox outputs are byte-identical for v24, v25, v26, v27, v28, v29, v30, v31, v32, v33, v34, v35, and v36.'
if command -v sha256sum >/dev/null 2>&1; then
    for version in 24 25 26 27 28 29 30 31 32 33 34; do
        sha256sum "$TMP/v$version.com"
    done
    sha256sum "$TMP/v35.bin" "$TMP/v36.bin"
elif command -v shasum >/dev/null 2>&1; then
    for version in 24 25 26 27 28 29 30 31 32 33 34; do
        shasum -a 256 "$TMP/v$version.com"
    done
    shasum -a 256 "$TMP/v35.bin" "$TMP/v36.bin"
fi
