# Базовый образ с Python (соответствует заданию использовать официальный образ)
FROM python:3.11-slim

# Рабочая директория внутри контейнера
WORKDIR /app

# Сначала зависимости — так слои лучше кэшируются
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Затем прикладываем код
COPY memory_info.py /app/memory_info.py

# Переменные окружения (как просят в задании)
ENV OUTPUT_DIR=/app/output
ENV OUTPUT_FILE=output.txt

# Точка монтирования для сохранения результата на хост (Persistence layer)
VOLUME ["/app/output"]

# Команда по умолчанию (одна в Dockerfile)
CMD ["python", "memory_info.py"]
