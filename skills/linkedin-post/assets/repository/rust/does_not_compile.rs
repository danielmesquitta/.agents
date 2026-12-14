//! The files in `does_not_compile/` contain errors on purpose.
//!
//! This test compiles each file and passes only if the build fails with the
//! expected error. If someone "fixes" one of those files, this test fails.

use std::env;
use std::fs;
use std::path::Path;
use std::process::Command;

/// Each file, and the text the compiler output must contain.
const EXPECTED: &[(&str, &str)] = &[("example_file.rs", "error[E0000]")];

#[test]
fn every_file_fails_with_its_expected_error() {
    let folder = Path::new(env!("CARGO_MANIFEST_DIR")).join("does_not_compile");
    let rustc = env::var("RUSTC").unwrap_or_else(|_| "rustc".to_string());

    for (file, expected) in EXPECTED {
        let output = Command::new(&rustc)
            .args(["--edition", "2024", "--emit=metadata", "--out-dir"])
            .arg(env!("CARGO_TARGET_TMPDIR"))
            .arg(folder.join(file))
            .output()
            .expect("rustc must be installed");
        let stderr = String::from_utf8_lossy(&output.stderr);

        assert!(!output.status.success(), "{file} compiled, but it must fail");
        assert!(
            stderr.contains(expected),
            "{file}: expected {expected} in the compiler output, got:\n{stderr}"
        );
    }
}

#[test]
fn every_file_in_the_folder_is_checked() {
    let folder = Path::new(env!("CARGO_MANIFEST_DIR")).join("does_not_compile");
    let mut found: Vec<String> = fs::read_dir(folder)
        .expect("the does_not_compile folder must exist")
        .map(|entry| entry.unwrap().file_name().into_string().unwrap())
        .collect();
    found.sort();

    let mut listed: Vec<&str> = EXPECTED.iter().map(|(file, _)| *file).collect();
    listed.sort();

    assert_eq!(found, listed, "add each new file to EXPECTED");
}
