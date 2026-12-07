.PHONY: all test check clean

all:
	@python3 generate.py

test:
	@python3 -m pytest test_llms.py -q

check:
	@python3 generate.py
	@git diff --quiet index.md llms.txt llms-full.txt \
		&& echo "Generated files are up to date." \
		|| (echo "ERROR: Generated files are stale. Run 'make' and commit."; exit 1)

clean:
	@rm -rf __pycache__ .pytest_cache
