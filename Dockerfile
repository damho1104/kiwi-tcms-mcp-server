FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir uv

COPY pyproject.toml ./
COPY README.md ./
COPY src ./src

RUN uv pip install --system -e .

EXPOSE 3000

CMD ["kiwi-tcms-mcp-server", "--host", "0.0.0.0", "--port", "3000"]
