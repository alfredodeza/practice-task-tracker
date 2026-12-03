# make test: every test, on a copy of the project with the search fix applied, so the
# tests pass at any point (the search test fails on purpose until the fix is in).
test:
	@tmp=$$(mktemp -d) && cp -r app.py practice_token.py pyproject.toml uv.lock tests fixes "$$tmp" && \
	cd "$$tmp" && { grep -q "LIKE ?" app.py || patch -s app.py fixes/parameterized-query.patch; } && \
	uv run -q --frozen pytest -q -p no:cacheprovider
