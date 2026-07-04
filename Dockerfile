# Use a base image compatible with the Raspberry Pi (ARM architecture)
FROM python:3.10-slim

# Set the working directory in the container.
WORKDIR /app

# Install the system dependencies.
RUN apt-get update \
	&& apt-get install -y gcc \
	&& apt-get install -y libglib2.0-0 \
	&& apt-get install -y libgl1-mesa-glx \
	&& rm -rf /var/lib/apt/lists/*

# Copy the requirements file and install dependencies.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Set PYTHONPATH to include /app (so Python can find the modules).
ENV PYTHONPATH="/app"

# Copy the entire project directory (excluding unnecessary files via .dockerignore).
COPY . .
# Manually exclude __pycache__.
RUN find /app -type d -name '__pycache__' -exec rm -rf {} +
# Remove other cache.
RUN rm -rf /root/.cache  # Clean up cache to save space


# Set the default command to start the system.
WORKDIR /app/controller
CMD ["python", "main.py"]