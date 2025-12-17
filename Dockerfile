FROM python:3.11-slim

WORKDIR /app

# Минимальные системные зависимости
RUN apt-get update && apt-get install -y \
    libglib2.0-0 \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 5000 7860

# Установка рабочей директории по умолчанию
WORKDIR /app/app