#!/usr/bin/env bash
# Verifies every Rust sample and records the artefacts the site shows.
#   good samples: rustfmt --check, clippy, rustc, then run; stdout -> _build/run/<stem>.txt
#   bad samples:  must fail with the code in their filename; stderr -> _build/errors/<stem>.txt
# The stamp written to _build/stamp.txt is what the pages print under every compiler block.
# Usage: bash tools/verify-samples.sh
set -u
export PATH="$HOME/.cargo/bin:$PATH"

root="$(cd "$(dirname "$0")/.." && pwd)"
# samples that read a relative path must see the same tree however the script
# is called, so run everything from the repo root
cd "$root" || exit 1
build="$root/../_build"
out="${TMPDIR:-/tmp}/rust-ar-verify"
mkdir -p "$out" "$build/run" "$build/errors"
fail=0
rows=()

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
        echo "FMT   $rel"; cat "$out/fmt.txt"; rows+=("| \`$rel\` | rustfmt | **fail** |"); fail=1; continue
    fi
    if ! clippy-driver $flags -D warnings "$f" -o "$out/bin" >"$out/clippy.txt" 2>&1; then
        echo "CLIPPY $rel"; cat "$out/clippy.txt"; rows+=("| \`$rel\` | clippy -D warnings | **fail** |"); fail=1; continue
    fi
    if ! rustc $flags "$f" -o "$out/bin" >"$out/rustc.txt" 2>&1; then
        echo "BUILD  $rel"; cat "$out/rustc.txt"; rows+=("| \`$rel\` | rustc | **fail** |"); fail=1; continue
    fi
    input="$root/code/inputs/$stem.txt"
    if [ -f "$input" ]; then
        "$out/bin" < "$input" >"$build/run/$stem.txt" 2>&1 || { echo "RUN    $rel"; cat "$build/run/$stem.txt"; rows+=("| \`$rel\` | run | **fail** |"); fail=1; continue; }
    elif ! "$out/bin" >"$build/run/$stem.txt" 2>&1; then
        echo "RUN    $rel"; cat "$build/run/$stem.txt"; rows+=("| \`$rel\` | run | **fail** |"); fail=1; continue
    fi
    rows+=("| \`$rel\` | rustfmt + clippy + rustc + run | pass |")
    echo "ok     $rel"
done

echo
# test files: compiled with --test, so the run prints the real test harness output
for f in "$root"/code/tests/*.rs; do
    [ -e "$f" ] || continue
    rel="${f#"$root"/}"
    stem="$(basename "$f" .rs)"
    if ! rustfmt --edition $edition --check "$f" >"$out/fmt.txt" 2>&1; then
        echo "FMT   $rel"; cat "$out/fmt.txt"; rows+=("| \`$rel\` | rustfmt | **fail** |"); fail=1; continue
    fi
    if ! clippy-driver $flags --test -D warnings "$f" -o "$out/bin" >"$out/clippy.txt" 2>&1; then
        echo "CLIPPY $rel"; cat "$out/clippy.txt"; rows+=("| \`$rel\` | clippy -D warnings | **fail** |"); fail=1; continue
    fi
    if ! rustc $flags --test "$f" -o "$out/bin" >"$out/rustc.txt" 2>&1; then
        echo "BUILD  $rel"; cat "$out/rustc.txt"; rows+=("| \`$rel\` | rustc --test | **fail** |"); fail=1; continue
    fi
    if ! "$out/bin" --test-threads=1 >"$build/run/$stem.txt" 2>&1; then
        echo "RUN    $rel"; cat "$build/run/$stem.txt"; rows+=("| \`$rel\` | tests pass | **fail** |"); fail=1; continue
    fi
    rows+=("| \`$rel\` | rustfmt + clippy + rustc --test + run | pass |")
    echo "ok     $rel"
done

echo
# samples that compile and then panic: the panic is the point, so the run must
# fail and its message is recorded where the pages can quote it
for f in "$root"/code/panics/*.rs; do
    [ -e "$f" ] || continue
    rel="${f#"$root"/}"
    stem="$(basename "$f" .rs)"
    if ! rustfmt --edition $edition --check "$f" >"$out/fmt.txt" 2>&1; then
        echo "FMT   $rel"; cat "$out/fmt.txt"; rows+=("| \`$rel\` | rustfmt | **fail** |"); fail=1; continue
    fi
    if ! rustc $flags "$f" -o "$out/bin" >"$out/rustc.txt" 2>&1; then
        echo "BUILD $rel"; cat "$out/rustc.txt"; rows+=("| \`$rel\` | rustc | **fail** |"); fail=1; continue
    fi
    if "$out/bin" >"$out/panic.txt" 2>&1; then
        echo "FAIL  $rel ran without panicking"; rows+=("| \`$rel\` | must panic | **fail** |"); fail=1; continue
    fi
    sed -E "s/thread 'main' \([0-9]+\)/thread 'main'/" "$out/panic.txt" | sed '/^$/d' >"$build/errors/$stem.txt"
    rows+=("| \`$rel\` | panics at run time, message recorded | pass |")
    echo "ok     $rel panics as intended"
done

echo
for f in "$root"/code/errors/*-bad.rs; do
    rel="${f#"$root"/}"
    stem="$(basename "$f" .rs)"
    if rustc $flags "$f" -o "$out/bin" >"$build/errors/$stem.txt" 2>&1; then
        echo "FAIL   $rel compiled, it must not"; rows+=("| \`$rel\` | must fail | **fail** |"); fail=1; continue
    fi
    # eNNNN-bad.rs must raise that exact code; any other *-bad.rs only has to fail.
    if [[ "$(basename "$f")" =~ ^e[0-9]{4}-bad\.rs$ ]]; then
        code="E$(basename "$f" | cut -d- -f1 | tr -d 'e')"
        cp "$build/errors/$stem.txt" "$build/errors/$(echo "$stem" | sed -E 's/-bad$//').txt"
        if ! grep -q "error\[$code\]" "$build/errors/$stem.txt"; then
            echo "FAIL   $rel did not raise $code"; grep -m3 '^error' "$build/errors/$stem.txt"; rows+=("| \`$rel\` | must fail with $code | **fail** |"); fail=1; continue
        fi
        rows+=("| \`$rel\` | must fail with $code | pass |")
        echo "ok     $rel fails with $code"
    else
        rows+=("| \`$rel\` | must fail to compile | pass |")
        echo "ok     $rel fails to compile"
    fi
done

echo
rustc_ver=$(rustc --version | cut -d' ' -f2)
clippy_ver=$(clippy-driver --version | cut -d' ' -f2)
fmt_ver=$(rustfmt --version | cut -d' ' -f2)
good=$(printf '%s\n' "${rows[@]}" | grep -c '| pass |')
{
  echo "# Verification record"
  echo
  echo "Generated by \`bash tools/verify-samples.sh\` on $(date -u +'%-d %B %Y')."
  echo
  echo "Toolchain: \`rustc $rustc_ver\`, \`clippy $clippy_ver\`, \`rustfmt $fmt_ver\`, edition $edition."
  echo
  echo "Each compiling sample is formatted, linted with \`-D warnings\`, compiled, and executed. Each \`*-bad.rs\` must fail to compile, and \`eNNNN-bad.rs\` must fail with the code in its name."
  echo
  echo "| File | Check | Result |"
  echo "| --- | --- | --- |"
  printf '%s\n' "${rows[@]}"
  echo
  echo "Total: $(printf '%s\n' "${rows[@]}" | wc -l | tr -d ' ') files, $good passing, $(( $(printf '%s\n' "${rows[@]}" | wc -l) - good )) failing."
} > "$root/VERIFICATION.md"

if [ "$fail" -eq 0 ]; then echo "all samples verified"; else echo "some samples failed"; fi
exit "$fail"
