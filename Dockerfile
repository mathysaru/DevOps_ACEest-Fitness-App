# Dockerfile
FROM python:3.11-slim
WORKDIR /app

# copy only what we need
COPY requirements.txt /app/
RUN pip install --no-cache-dir --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host=files.pythonhosted.org -r requirements.txt


COPY app /app/app
COPY versions /app/versions

ENV PYTHONPATH=/app
EXPOSE 5000
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:5000", "app.aceest_api:app"]
