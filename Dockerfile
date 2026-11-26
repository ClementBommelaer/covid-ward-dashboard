FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY .streamlit/config.toml .streamlit/config.toml
COPY covid.py .
COPY assets/ assets/
COPY src/data.csv src/data.csv

EXPOSE 8501

CMD ["streamlit", "run", "covid.py", "--server.port=8501", "--server.address=0.0.0.0", "--browser.gatherUsageStats=false", "--server.headless=true"]