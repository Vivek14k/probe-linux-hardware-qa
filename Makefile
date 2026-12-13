.PHONY: eval test lint types

eval:
	uv run python eval/run_eval.py

test:
	uv run pytest

lint:
	uv run ruff format --check .
	uv run ruff check .

types:
	uv run mypy app
