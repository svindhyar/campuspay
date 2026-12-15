CampusPay 

# run code
uv sync --extra dev

uv run pytest

uv run pytest --cov=src --cov-branch --cov-report=term-missing

