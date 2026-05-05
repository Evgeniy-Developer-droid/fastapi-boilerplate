.PHONY: install dev start worker migrate migrate-auto downgrade test lint format docker-up docker-down docker-dev

install:
	poetry install

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

start:
	uvicorn app.main:app --host 0.0.0.0 --port 8000

worker:
	taskiq worker app.tasks.broker:broker app.tasks.examples --reload

migrate:
	alembic upgrade head

migrate-auto:
	alembic revision --autogenerate -m "$(msg)"

downgrade:
	alembic downgrade -1

test:
	pytest --cov=app --cov-report=term-missing -v

lint:
	ruff check app tests

format:
	ruff format app tests

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down -v

docker-dev:
	docker compose -f docker-compose.dev.yml up --build
