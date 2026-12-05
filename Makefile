.PHONY: api locust dashboard install
install:
	uv sync
api:
	uv run uvicorn app:app --port 8000

locust:
	uv run locust -f locustfile.py 

dashboard:
	uv run streamlit run dashboard.py