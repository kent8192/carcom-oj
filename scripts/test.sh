#!/usr/bin/env bash
set -euo pipefail
# shellcheck source=lib.sh
source "$(dirname "$0")/lib.sh"

contest="${1:?usage: test.sh CONTEST ALIAS [ignored args...]}"
alias_="${2:?usage: test.sh CONTEST ALIAS [ignored args...]}"
shift 2
require_cmd cargo jq yq

pkg_dir="$CONTESTS_DIR/$contest"
[ -d "$pkg_dir" ] || die "contest not found: $pkg_dir"

url="$(meta_get "$contest" --arg a "$alias_" \
    '.problems[] | select(.alias==$a) | .url')"
[ -n "$url" ] && [ "$url" != "null" ] \
    || die "alias '$alias_' not found in $contest"

profile="$(cfg_get rust.profile)"
if [ "$profile" = "release" ]; then
    build_flags=(--release)
else
    build_flags=()
fi

info "building $contest::$alias_  (profile=$profile)"
bin_path="$(cargo build "${build_flags[@]}" \
    --manifest-path "$pkg_dir/Cargo.toml" \
    --bin "$alias_" \
    --message-format=json \
    | jq -r --arg bin "$alias_" 'select(.reason=="compiler-artifact" and .target.name==$bin and .executable != null) | .executable' \
    | tail -n 1)"
[ -x "$bin_path" ] || die "binary not produced: $bin_path"

tests_dir="$pkg_dir/tests/$alias_"
[ -d "$tests_dir" ] || die "no test directory: $tests_dir (run 'just dl $contest $alias_')"

info "running local sample tests"
RUST_BACKTRACE="${OJ_RUST_BACKTRACE:-0}" exec "$SCRIPT_DIR/local-test.sh" \
    "$bin_path" \
    "$tests_dir" \
    "$@"
