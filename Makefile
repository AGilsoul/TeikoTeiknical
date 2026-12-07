.PHONY: setup pipeline dashbaord

setup: requirements.txt
	pip install -r requirements.txt

pipeline: run.py
	python ./run.py

dashboard: streamlit_dashboard.py
	streamlit run ./streamlit_dashboard/streamlit_dashboard.py --server.headless true