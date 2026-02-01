# Use an official Python runtime as a parent image
FROM python:3.10-slim

# Create a non-privileged user to run the app
RUN adduser --disabled-password --gecos "" appuser

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code into the container
COPY . .

# Create directory for processed data and set permissions
RUN mkdir -p data/processed && chown -R appuser:appuser /app

# Switch to the non-privileged user
USER appuser

# Define the command to run your app
CMD ["python", "main.py"]
