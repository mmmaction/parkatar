FROM python:3.10-slim

# Set the working directory
WORKDIR /app

# Copy your application's requirements and install them
COPY requirements.txt /app/

RUN pip install -r /app/requirements.txt

# Copy your application code into the container
COPY parkatar.py /app/
COPY public /app/public

EXPOSE 8080

CMD ["python", "-m", "chainlit", "run", "parkatar.py", "-h", "--port", "8080"]