# Use an official Python runtime as a parent image
FROM python:3.9-slim-buster

# Set the working directory in the container
WORKDIR /app

# Copy the current directory contents into the container at /app
COPY . /app

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

# Expose the port the app runs on
EXPOSE 5000

# Define environment variable
ENV FLASK_APP=backend/wsgi.py

# Run the application using Gunicorn for production
# Gunicorn will serve the Flask app through the wsgi.py entry point
# The --bind 0.0.0.0:5000 makes the app accessible from outside the container
# The --workers parameter can be adjusted based on available CPU cores and expected load
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "backend.wsgi:app"]
