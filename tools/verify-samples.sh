#!/usr/bin/env bash
# Verifies every Rust sample and records the artefacts the site shows.
#   good samples: rustfmt --check, clippy, rustc, then run; stdout -> _build/run/<stem>.txt
#   bad samples:  must fail with the code in their filename; stderr -> _build/errors/<stem>.txt
# The stamp written to _build/stamp.txt is what the pages print under every compiler block.
# Usage: bash tools/verify-samples.sh
set -u
export PATH="$HOME/.cargo/bin:$PATH"

root="$(cd "$(dirname "$0")/.." && pwd)"
build="$root/../_build"
out="${TMPDIR:-/tmp}/rust-ar-verify"
mkdir -p "$out" "$build/run" "$build/errors"
fail=0

edition=2021
flags="--edition $edition"

{
  echo "rustc $(rustc --version)"
  echo "clippy $(clippy-driver --version)"
  echo "edition $edition"
  echo "flags $flags"
  echo "captured $(date -u +%Y-%m-%dT%H:%M:%SZ)"
} > "$build/stamp.txt"

echo "rustc $(rustc --version)"
echo "clippy $(clippy-driver --version)"
echo

for f in "$root"/code/chapters/*.rs "$root"/code/exercises/*.rs "$root"/code/errors/*-good.rs; do
    rel="${f#"$root"/}"
    stem="$(basename "$f" .rs)"
    if ! rustfmt --edition $edition --check "$f" >"$out/fmt.txt" 2>&1; then
        echo "FMT   $rel"; cat "$out/fmt.txt"; fail=1; continue
    fi
    if ! clippy-driver $flags -D warnings "$f" -o "$out/bin" >"$out/clippy.txt" 2>&1; then
        echo "CLIPPY $rel"; cat "$out/clippy.txt"; fail=1; continue
    fi
    if ! rustc $flags "$f" -o "$out/bin" >"$out/rustc.txt" 2>&1; then
        echo "BUILD  $rel"; cat "$out/rustc.txt"; fail=1; continue
    fi
    input="$root/code/inputs/$stem.txt"
    if [ -f "$input" ]; then
        "$out/bin" < "$input" >"$build/run/$stem.txt" 2>&1 || { echo "RUN    $rel"; cat "$build/run/$stem.txt"; fail=1; continue; }
    elif ! "$out/bin" >"$build/run/$stem.txt" 2>&1; then
        echo "RUN    $rel"; cat "$build/run/$stem.txt"; fail=1; continue
    fi
    echo "ok     $rel"
done

echo
for f in "$root"/code/errors/*-bad.rs; do
    rel="${f#"$root"/}"
    stem="$(basename "$f" .rs)"
    if rustc $flags "$f" -o "$out/bin" >"$build/errors/$stem.txt" 2>&1; then
        echo "FAIL   $rel compiled, it must not"; fail=1; continue
    fi
    # eNNNN-bad.rs must raise that exact code; any other *-bad.rs only has to fail.
    if [[ "$(basename "$f")" =~ ^e[0-9]{4}-bad\.rs$ ]]; then
        code="E$(basename "$f" | cut -d- -f1 | tr -d 'e')"
        if ! grep -q "error\[$code\]" "$build/errors/$stem.txt"; then
            echo "FAIL   $rel did not raise $code"; grep -m3 '^error' "$build/errors/$stem.txt"; fail=1; continue
        fi
        echo "ok     $rel fails with $code"
    else
        echo "ok     $rel fails to compile"
    fi
done

echo
if [ "$fail" -eq 0 ]; then echo "all samples verified"; else echo "some samples failed"; fi
exit "$fail"
