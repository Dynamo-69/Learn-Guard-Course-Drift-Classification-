# Use an official Python runtime as a parent image
FROM python:3.9-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --default-timeout=1000 --retries=10 --no-cache-dir -r requirements.txt

# Copy the project directories into the container
COPY ./backend /app/backend
COPY ./ml /app/ml
COPY ./frontend /app/frontend
COPY ./data /app/data

# Copy the .env file if it exists
COPY .env* .

# Set environment variables
ENV PYTHONPATH="/app:/app/backend:/app/ml:${PYTHONPATH}"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Make port 8000 available to the world outside this container
EXPOSE 8000

# Run main.py when the container launches
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
