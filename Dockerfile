FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy entrypoint script first and make it executable
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

COPY src/ .

# Create data directory for SQLite database
RUN mkdir -p data

EXPOSE 8000

# Use entrypoint script to handle migrations and startup
ENTRYPOINT ["/entrypoint.sh"]