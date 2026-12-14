.PHONY: all check fmt fmt-check lint test examples failures help

ALL := $(sort $(basename $(notdir $(wildcard examples/*.rs))))
# An example whose name ends in _fails must exit with an error on purpose.
FAILING := $(filter %_fails,$(ALL))
EXAMPLES := $(filter-out %_fails,$(ALL))

all: check

check: fmt-check lint test examples failures ## Everything CI runs

fmt: ## Format the code
	cargo fmt

fmt-check: ## Check formatting without changing files
	cargo fmt -- --check

lint: ## Run clippy and treat warnings as errors
	cargo clippy --all-targets -- -D warnings

test: ## Run the tests, including the check of does_not_compile/
	cargo test

examples: ## Run every example that must succeed
	@for example in $(EXAMPLES); do \
		echo "== $$example"; \
		cargo run --quiet --example $$example || exit 1; \
	done

failures: ## Run every example that must fail, and check that it fails
	@for example in $(FAILING); do \
		echo "== $$example (must fail)"; \
		if cargo run --quiet --example $$example; then \
			echo "$$example succeeded, but it must fail"; exit 1; \
		fi; \
	done

help: ## List the commands
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | sed -E 's/:.*## /\t/'
