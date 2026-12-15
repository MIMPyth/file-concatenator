install:
	python -m pip install --upgrade pip
	python -m pip install -r requirements.txt

lint:
	python -m pylint final2.py main.py test_final2.py

format:
	python -m black .

format-check:
	python -m black --check --diff .

test:
	python -m pytest -v

run:
	python main.py

all: install lint format-check test

.PHONY: install lint format format-check test run all
