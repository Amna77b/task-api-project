FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (better layer caching: rebuilds only when
# requirements.txt changes, not on every code change)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

EXPOSE 5000

CMD ["python", "app.py"]