# Use an official Python base image
FROM python:3.11-slim

# Set work directory
WORKDIR /app

# Install system deps (if needed for Streamlit/OpenAI requests)
RUN apt-get update && apt-get install -y \
    build-essential curl git && \
    rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app files
COPY . .

# Expose Streamlit port
EXPOSE 8501

# Streamlit default CMD
CMD ["streamlit", "run", "linkedin_post_ui.py", "--server.port=8501", "--server.address=0.0.0.0"]
