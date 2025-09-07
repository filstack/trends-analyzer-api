# Многоступенчатый Docker образ для Trends Analyzer
FROM python:3.11-slim as base

# Метаданные
LABEL maintainer="trends-analyzer"
LABEL version="1.0.0"
LABEL description="Персональный Тренд-Анализатор с поддержкой Google Trends"

# Переменные окружения для Python
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Создание пользователя для безопасности
RUN groupadd -r trends && useradd -r -g trends trends

# Обновление пакетов и установка системных зависимостей
RUN apt-get update && apt-get install -y \
    # Основные утилиты
    wget \
    gnupg \
    unzip \
    curl \
    # Зависимости для Chrome
    fonts-liberation \
    libasound2 \
    libatk-bridge2.0-0 \
    libatk1.0-0 \
    libatspi2.0-0 \
    libcups2 \
    libdbus-1-3 \
    libdrm2 \
    libgtk-3-0 \
    libnspr4 \
    libnss3 \
    libwayland-client0 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    xdg-utils \
    # Виртуальный дисплей для headless режима
    xvfb \
    # Дополнительные шрифты
    fonts-noto-color-emoji \
    fonts-noto-cjk \
    && rm -rf /var/lib/apt/lists/*

# Установка Google Chrome
RUN wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" > /etc/apt/sources.list.d/google-chrome.list \
    && apt-get update \
    && apt-get install -y google-chrome-stable \
    && rm -rf /var/lib/apt/lists/*

# Настройка рабочей директории
WORKDIR /app

# Этап установки зависимостей
FROM base as dependencies

# Копирование файла зависимостей
COPY requirements.txt .

# Установка Python пакетов
RUN pip install --upgrade pip setuptools wheel \
    && pip install -r requirements.txt

# Этап производства
FROM dependencies as production

# Копирование исходного кода приложения
COPY app/ ./app/
COPY run_api.py .

# Настройка прав доступа
RUN chown -R trends:trends /app

# Создание директорий для логов и кэша
RUN mkdir -p /app/logs /app/cache /tmp/chrome-user-data \
    && chown -R trends:trends /app/logs /app/cache /tmp/chrome-user-data

# Переключение на непривилегированного пользователя
USER trends

# Переменные окружения для Chrome
ENV DISPLAY=:99 \
    CHROME_BIN=/usr/bin/google-chrome \
    CHROME_PATH=/usr/bin/google-chrome \
    CHROMIUM_PATH=/usr/bin/google-chrome \
    GOOGLE_CHROME_BIN=/usr/bin/google-chrome \
    # Настройки для headless режима
    CHROME_OPTS="--headless --no-sandbox --disable-dev-shm-usage --disable-gpu --window-size=1920,1080" \
    # Переменные приложения
    APP_HOST=0.0.0.0 \
    APP_PORT=8000 \
    LOG_LEVEL=INFO

# Порт для FastAPI
EXPOSE 8000

# Создание скрипта запуска с xvfb
RUN echo '#!/bin/bash\n\
# Запуск виртуального дисплея в фоне\n\
Xvfb :99 -screen 0 1920x1080x24 &\n\
# Ожидание инициализации дисплея\n\
sleep 2\n\
# Запуск приложения\n\
exec python run_api.py' > /app/start.sh \
    && chmod +x /app/start.sh

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health || exit 1

# Запуск приложения
CMD ["/app/start.sh"]
