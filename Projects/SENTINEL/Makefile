.PHONY: setup data etl train test lint api app demo
setup:
	pip install -r requirements.txt
data:            ## simulated demo data (labeled SIMULATED). For real data see README.
	python run.py data
etl:
	python run.py etl
train:
	python run.py train
test:
	pytest -q
lint:
	ruff check .
api:
	uvicorn backend.main:app --reload --port 8000
app:
	streamlit run frontend/app.py
demo:
	python run.py demo
