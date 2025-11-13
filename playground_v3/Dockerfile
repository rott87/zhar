FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY server.py .
COPY formatter.py .
COPY static/ ./static/
COPY templates/ ./templates/

# Expose port
EXPOSE 8080

# Run server
CMD ["python", "server.py"]

