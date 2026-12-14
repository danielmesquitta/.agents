// The folders in _does_not_compile/ contain errors on purpose.
//
// This test builds each folder and passes only if the build fails with the
// expected error. If someone "fixes" one of those files, this test fails.
//
// The go tool skips folders that start with "_", so "go build ./..." and
// "go vet ./..." do not see them.
package examples

import (
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"
)

// Each folder, and the text the compiler output must contain.
var expected = map[string]string{
	"example_folder": "the expected compiler message",
}

func TestDoesNotCompile(t *testing.T) {
	entries, err := os.ReadDir("_does_not_compile")
	if err != nil {
		t.Fatal(err)
	}
	if len(entries) != len(expected) {
		t.Fatalf("found %d folders, but expected lists %d: add each new folder", len(entries), len(expected))
	}
	for _, entry := range entries {
		want, ok := expected[entry.Name()]
		if !ok {
			t.Fatalf("%s has no expected error: add it to expected", entry.Name())
		}
		dir := "./" + filepath.Join("_does_not_compile", entry.Name())
		out, err := exec.Command("go", "build", "-o", os.DevNull, dir).CombinedOutput()
		if err == nil {
			t.Errorf("%s compiled, but it must fail", entry.Name())
		}
		if !strings.Contains(string(out), want) {
			t.Errorf("%s: expected %q in the compiler output, got:\n%s", entry.Name(), want, out)
		}
	}
}
