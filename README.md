# carcom-oj

A Rust workspace template for competitive programming.

This repository recreates the main `cargo-compete` workflow with
[`online-judge-tools`](https://github.com/online-judge-tools/oj) (`oj`),
[`online-judge-api-client`](https://github.com/online-judge-tools/api-client)
(`oj-api`), Just, and small shell/Python scripts.

- Supported sites: AtCoder / AtCoder Problems virtual contests / Codeforces / yukicoder
- Language: Rust, targeting AtCoder's Rust 1.89.0 / edition 2024 environment
- Submission flow: bundle local `cp-lib` into a single file, then submit with `oj submit`

## Use As A Template

Create your own repository from GitHub's `Use this template`, or clone it and replace the remote.

```sh
git clone <your-repository-url> my-oj
cd my-oj
git remote -v
```

Rename the visible project name if needed. This is not required for functionality, but it is worth doing early if the repository will be shared.

```sh
perl -pi -e 's/carcom-oj/my-oj/g' README.md pyproject.toml
```

The intended template state has an empty `contests/` directory and no generated contests committed. If you delete generated contests to restore the template state, also reset `Cargo.toml` workspace members to only `["cp-lib"]`.

```toml
members = ["cp-lib"]
```

## Setup

Example for macOS.

```sh
brew install just jq yq uv
rustup install 1.89.0
just setup
```

`just setup` creates a repository-local `.venv` and installs Python dependencies such as `online-judge-tools`, `online-judge-api-client`, and Selenium. Dependencies are declared in `pyproject.toml` and locked by `uv.lock`. Each `just` recipe prefers the local `.venv` versions of `oj` and `oj-api`.

AtCoder's login page uses Cloudflare Turnstile, so `oj`'s CUI login often cannot complete. Log in to AtCoder with a normal browser, copy the `REVEL_SESSION` cookie from developer tools, then import it.

```sh
ATCODER_REVEL_SESSION='...' just login-cookie
```

Only use the WebDriver login path when you explicitly want to try it.

```sh
OJ_USE_BROWSER=always just login atcoder
```

## Validation

Immediately after cloning the template, first check the dependencies and root workspace.

```sh
just
just setup
cargo check --workspace
```

Then validate contest generation and sample testing with a small AtCoder contest.

```sh
just new https://atcoder.jp/contests/abc001
just ls abc001
just test abc001 1
```

AtCoder Problems virtual contests use their UUID as the local contest name and
zero-based problem aliases.

```sh
just new 'https://kenkoooo.com/atcoder/#/contest/show/<UUID>'
just ls <UUID>
just test <UUID> 0
```

Right after `just new`, `1.rs` is only a TODO skeleton, so `just test abc001 1` will fail. For ABC001 1, solve `contests/abc001/src/bin/1.rs` and run the test again.

```rust
use proconio::input;

fn main() {
    input! {
        h1: i32,
        h2: i32,
    }

    println!("{}", h1 - h2);
}
```

To re-download samples:

```sh
just dl abc001 1
just test abc001 1
```

To open the problem page:

```sh
just open abc001 1
```

Submit only after you are logged in and sample tests pass. This performs a real submission, so do not run it casually just for validation.

```sh
just submit abc001 1 -- --yes
```

## Commands

All commands use `just <recipe>`. Run `just` to list available recipes.

| Recipe | Purpose |
| --- | --- |
| `just setup` | Create `.venv` and sync Python dependencies |
| `just login SITE` | Log in (`atcoder` / `codeforces` / `yukicoder`) |
| `just login-cookie` | Import an AtCoder `REVEL_SESSION` copied from a browser |
| `just new CONTEST_URL` | Generate an AtCoder or AtCoder Problems contest package and download all sample cases |
| `just add CONTEST PROBLEM_URL` | Add one problem to an existing contest |
| `just dl CONTEST ALIAS` | Re-download samples |
| `just test CONTEST ALIAS [...]` | Run `cargo build`, then repo-local sample tests |
| `just submit CONTEST ALIAS [...]` | Run tests, bundle local `cp-lib`, then `oj submit` |
| `just open CONTEST ALIAS` | Open the problem page in a browser |
| `just ls CONTEST` | List problems in a contest |

Extra arguments for `just submit` are forwarded to `oj submit`. `just test` accepts extra arguments for compatibility, but the repo-local sample runner ignores them and prints a warning.

```sh
just test abc300 a
just submit abc300 a -- --no-test --yes
```

## Typical Workflow

```sh
just login-cookie
just new https://atcoder.jp/contests/abc300
$EDITOR contests/abc300/src/bin/a.rs
just test abc300 a
just submit abc300 a -- --yes
```

To add a single problem to an existing contest:

```sh
just add abc300 https://atcoder.jp/contests/abc300/tasks/abc300_b
just test abc300 b
```

## Directory Layout

```text
carcom-oj/
├── Justfile                    # Entry point
├── config.toml                 # Language IDs, toolchain, and test settings
├── rust-toolchain.toml         # rustc 1.89.0, matching AtCoder
├── Cargo.toml                  # Workspace root
├── cp-lib/                     # Shared library, appended by scripts/bundle.py
├── templates/                  # Contest and problem templates
├── scripts/                    # Shell scripts called by Justfile
└── contests/<contest>/
    ├── Cargo.toml              # Workspace member; each problem is a [[bin]]
    ├── src/bin/<alias>.rs      # One problem = one binary
    ├── tests/<alias>/          # sample-*.in/.out files from oj download
    └── meta.json               # Alias, URL, title, TLE, and MLE
```

## Configuration

Customize behavior in `config.toml`.

| Key | Purpose |
| --- | --- |
| `rust.profile` | `release` is recommended. `debug` is likely to TLE on AtCoder |
| `test.auto_before_submit` | Whether to run tests automatically before `submit` |
| `download.timeout_sec` | Maximum seconds to wait for each problem's sample download during `new` |
| `<site>.language_id` | Default submission language ID. Overridden when `oj-api guess-language-id` succeeds |

## Growing The Library

Add `pub mod foo;` to `cp-lib/src/lib.rs`, then use it from problems with `use cp_lib::foo;` or `use cp_lib::*;`. On submission, `scripts/bundle.py` appends `cp-lib` as `mod cp_lib` and recursively expands `pub mod foo;` from `cp-lib/src/foo.rs` or `cp-lib/src/foo/mod.rs`. External crates such as `proconio` and `itertools` remain normal judge-side dependencies.

## Limitations And Known Behavior

- `oj submit` requires a filename, so submissions go through `/tmp/carcom-<contest>-<alias>.rs`.
- Real-time submission watching, equivalent to `cargo compete watch submissions`, is not implemented. For AtCoder, the submissions page is opened after submission.
- System test download, `oj download --system`, does not have a dedicated recipe. Run `oj download --system` manually if needed.
- Rated participation registration on AtCoder is not implemented. Press the participation button in your browser beforehand.
- AtCoder Problems does not expose problem limits in its virtual-contest response, so generated metadata uses 2 seconds and 1024 MiB for display.
