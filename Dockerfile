# FROM ubuntu:latest

# RUN apt-get update && \
#     apt-get install -y python3 python3-pip python3.12-venv python3.12-poetry


# RUN python3 -m venv /opt/venv
# ENV PATH="/opt/venv/bin:$PATH"

# WORKDIR /app
# COPY . /app
# COPY poetry.toml pyproject.toml ./

# RUN poetry config virtualenvs.create true
# RUN poetry install

# EXPOSE 8000


# CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# Use the latest Ubuntu image
FROM ubuntu:latest

# Set environment variables to avoid interactive prompts during package installation
ENV DEBIAN_FRONTEND=noninteractive

# Update the package list and install necessary packages
RUN apt-get update && \
    apt-get install -y \
    python3 \
    python3-pip \
    curl \
    build-essential \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

# Add Poetry to PATH
ENV PATH="/root/.local/bin:$PATH"

# Set the working directory in the container
WORKDIR /app

# Copy the pyproject.toml and poetry.lock files (if available)
COPY pyproject.toml poetry.lock* ./

RUN poetry config virtualenvs.create false

# Install dependencies using Poetry
RUN poetry install --no-root

# Copy the rest of your application code
COPY . .

RUN poetry add pydantic-settings@latest
# Expose the port that FastAPI will run on
EXPOSE 8000

# Command to run the FastAPI application using Uvicorn
CMD ["python3", "start.py"]
