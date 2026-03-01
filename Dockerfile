# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Install system dependencies for PostgreSQL
RUN apt-get update && apt-get install -y libpq-dev gcc && rm -rf /var/lib/apt/lists/*

# Set the working directory inside the container to /app
WORKDIR /app

# 1. Copy requirements from the ROOT of your project
COPY requirements.txt .

# 2. Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy the rest of the project (the 'app' folder, etc.)
COPY . .

# 4. Set the command to run main.py which is inside the app/ folder
# Because we copied everything to /app, your script is at /app/app/main.py
CMD ["python", "app/main.py"]
