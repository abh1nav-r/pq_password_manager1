FROM python:3.9-slim

# Install system dependencies
RUN apt-get update &&     apt-get install -y gcc python3-dev libssl-dev &&     rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY . .

# Initialize database
RUN python -c "from app import app, db; with app.app_context(): db.create_all()"

EXPOSE 5000
CMD ["python", "app.py"]
