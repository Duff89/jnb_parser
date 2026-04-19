FROM python:3.12-slim

WORKDIR /app

RUN pip install poetry

RUN poetry self add poetry-plugin-export

COPY pyproject.toml poetry.lock* /app/

# export requirements
RUN poetry export -f requirements.txt --without-hashes -o requirements.txt

RUN pip install -r requirements.txt

COPY . /app

CMD ["python", "main.py"]