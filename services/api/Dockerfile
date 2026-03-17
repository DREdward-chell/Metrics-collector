FROM python:3.13-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем зависимости
COPY services/api/requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем ВСЮ папку app (важно!)
COPY services/api/app /app/app

# Создаем __init__.py если его нет (на всякий случай)
RUN touch /app/app/__init__.py

# Устанавливаем PYTHONPATH
ENV PYTHONPATH="/app:${PYTHONPATH}"

# Проверяем структуру (отладка)
RUN echo "=== STRUCTURE ===" && \
    ls -la /app && \
    echo "=== APP DIR ===" && \
    ls -la /app/app && \
    echo "=== PYTHONPATH ===" && \
    python3 -c "import sys; print(sys.path)"

# Запускаем с абсолютным путем
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]