FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
# Results are written to /app/results (mount a folder there to keep them: see README)
CMD ["bash", "run_all.sh"]
