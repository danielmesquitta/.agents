# The example repository

Every post has a public repository at `https://github.com/danielmesquitta/<name>`. It lets a reader run the code from the slides and try more cases. One post, one repository.

## The one rule

All code compiles and runs. An error may stay only when the error is the lesson. Such an error must be:

1. **Marked in the file.** The first comment says the error is intentional, names the expected error and the slide, and says how to fix it.
2. **Kept out of the normal build**, so the project still compiles.
3. **Checked by a test.** The test passes only when the file fails with the expected error.
4. **Listed in the README**, in the section "Intentional errors".

Never comment code out to hide an error. Never leave an error that is not the lesson.

## Plan it in the draft

Add `repository` to content.json (see [the template guide](template.md)). The review ID covers it, so Daniel's approval of the draft is also his approval of this repository.

- **Name.** Use the post slug. Check that it is free: `gh repo view danielmesquitta/<name>` must report that the repository does not exist. If the name is taken, choose a close name and say so in the review.
- **Description.** One sentence, at most 350 characters. It becomes the GitHub description.
- **Examples.** One line for each file a reader will run or read, with the slide it belongs to.

Write the code in `repo/` inside the post folder from the start. Test the slide code there, so the published code is the tested code. Do not run `git init` or contact GitHub before both approvals.

A post with no code on its slides still gets a repository: write a small runnable example of the concept, in Go or Rust. If no useful example exists, use `{"skip": "<reason>"}`, explain it in the review, and let Daniel decide.

## Layout

Every repository has these files:

- `README.md`
- `LICENSE`: copy `<skill-dir>/assets/repository/LICENSE` and replace YEAR with the current year.
- `Makefile` with a `check` target. `make check` checks the format, runs the linter, runs the tests and runs every example.
- `.github/workflows/ci.yml`, which runs `make check`.
- `.gitignore` for build output.

Number the examples in the order of the slides. Use the same identifiers as the slides. An example prints what happens and checks its own result (`assert!` in Rust, an error exit in Go), so a wrong result stops `make check`.

The slides may wrap lines to fit the page. The repository uses the normal formatter width.

### Rust

Copy `Makefile`, `ci.yml` and `does_not_compile.rs` from `<skill-dir>/assets/repository/rust/`.

```text
Cargo.toml                    edition, rust-version, license = "MIT", publish = false
Cargo.lock                    commit it
src/lib.rs                    shared types, with unit tests
examples/01_name.rs           cargo run --example 01_name
does_not_compile/name.rs      intentional compile errors; Cargo does not build this folder
tests/does_not_compile.rs     compiles each of those files and expects the error
.github/workflows/ci.yml
```

- Each file in `does_not_compile/` is complete on its own, with its own `main`.
- List each file in `EXPECTED` in `tests/does_not_compile.rs` with its error code, such as `error[E0277]`. Use the code, not the message text: messages change between compiler versions.
- Put crates that only the examples use, such as `anyhow`, in `[dev-dependencies]`.
- State the oldest Rust version that works in `rust-version` only if you tested it.

### Go

Copy `Makefile`, `ci.yml` and `does_not_compile_test.go` from `<skill-dir>/assets/repository/go/`.

```text
go.mod                              module github.com/danielmesquitta/<name>
examples/01-name/main.go            go run ./examples/01-name
_does_not_compile/name/main.go      intentional compile errors
does_not_compile_test.go            builds each of those folders and expects the error
.github/workflows/ci.yml
```

- The `go` tool skips folders that start with `_`. So `go build ./...`, `go vet ./...` and `go test ./...` do not see `_does_not_compile/`.
- Set the package name in `does_not_compile_test.go`, and list each folder in `expected` with a part of the compiler message.
- `gofmt` still reads those files, so they must be formatted and must parse.

### Errors at run time

An example that must fail when it runs (a panic, a detected deadlock, an error exit) ends its name with `_fails` in Rust or `-fails` in Go, for example `05_unwrap_fails.rs`. The Makefile runs it and expects a failure. Its first comment and the README say that it fails on purpose, and what the reader will see.

Every example must end. If the lesson is code that would wait forever, give the example its own time limit.

### Other languages

Follow the same rules with the standard tools of that language: one command that checks everything, examples that run with one documented command, and intentional errors kept apart and checked by a test.

## README

Write it with the plain-english skill. A reader who has never seen the post must be able to run the code. Use this order:

1. **Title and badge.** The post title, then the CI badge.
2. **What this shows.** Two to four sentences on the concept.
3. **Requirements.** The tools and the version you tested with.
4. **Run an example.** Clone, change folder, one run command, and the real output you saw.
5. **The examples.** A table: example, slide, what it shows.
6. **Intentional errors.** A table: file, slide, why it fails, expected error. Then the command that shows one error and the important lines of real output. Leave this section out if there are none.
7. **Check everything.** `make check`, and the same steps without `make`.
8. **Sources.** The sources of the post.
9. **License.**

Copy output from a real run. Do not link to the LinkedIn post: it does not exist yet. Do not put the PDF, the slides or the previews in the repository.

## Publish

Do this in step 5 of the skill, after Daniel approved the draft and the slides passed their checks. That approval is the permission. Do not ask again.

Before the first commit, look up the latest major version of each action in `ci.yml`, for example `gh api repos/actions/checkout/releases/latest --jq .tag_name`, and update the file.

```sh
cd repo
make check                                   # must pass
gh repo view danielmesquitta/<name>          # must not exist
git init -b main
git add .
git status --short                           # read the list before you commit
git commit -m "feat: Add examples for <topic>"
gh repo create danielmesquitta/<name> --public \
  --description "<description>" --source . --remote origin --push
gh repo edit danielmesquitta/<name> --add-topic <language> --add-topic examples
```

Then prove that the published copy works:

1. Clone the repository into a new temporary folder and run `make check` there. This finds files that were never committed.
2. Check the first CI run: `gh run list --repo danielmesquitta/<name> --limit 1`. Wait until it has finished. If it failed, read it with `gh run view --log-failed`, fix the cause, and push a new commit.

Report the repository URL and both results when you deliver.

## Limits

- Create repositories only under `danielmesquitta`, and only as public.
- If the name already exists and is not the repository of this post, stop and ask.
- Read `git status --short` before each commit. Commit code only: no secrets, tokens, `.env` files, personal data, slides or previews.
- Never delete a repository, rewrite its history or force-push. Fix a mistake with a new commit.
- After the repository exists, a code change on a slide needs the same change in `repo/`, a passing `make check`, and a new commit and push. If the change adds or removes an example, update the README and `repository` in content.json too.
