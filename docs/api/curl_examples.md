# cURL Examples для Персонального Тренд-Анализатора API

Эта документация содержит готовые примеры cURL запросов для всех эндпоинтов API.

## Переменные среды

Для удобства установите базовый URL:

```bash
# Локальная разработка
export BASE_URL="http://localhost:8000"

# Production
export BASE_URL="https://your-domain.com"
```

## 🏠 Информация о сервисе

### Получить общую информацию

```bash
curl -X GET "${BASE_URL}/" \
  -H "Content-Type: application/json" \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
{
  "service": "Персональный Тренд-Анализатор",
  "version": "1.0.0",
  "status": "running",
  "docs": "/docs",
  "endpoints": {
    "analyze": "POST /api/v1/analyze",
    "batch_analyze": "POST /api/v1/analyze/batch",
    "health": "GET /api/v1/health",
    "status": "GET /api/v1/status"
  }
}
```

## 🔍 Мониторинг

### Health Check

```bash
curl -X GET "${BASE_URL}/api/v1/health" \
  -H "Content-Type: application/json" \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
{
  "status": "healthy",
  "service": "trends-analyzer",
  "version": "1.0.0",
  "timestamp": 1647875400.0,
  "checks": {
    "trends_service": "ok",
    "browser_available": "ok"
  }
}
```

### Статистика сервиса

```bash
curl -X GET "${BASE_URL}/api/v1/status" \
  -H "Content-Type: application/json" \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
{
  "service": "trends-analyzer",
  "version": "1.0.0",
  "uptime": 3600.0,
  "status": "running",
  "features": {
    "fast_trends": true,
    "headless_browser": true,
    "batch_processing": true,
    "cors_enabled": true,
    "caching": true
  },
  "limits": {
    "max_batch_size": 10,
    "timeout_seconds": 60,
    "rate_limit": "10 requests/minute",
    "cache_stats": {
      "entries": 45,
      "hit_rate": 0.78,
      "size_mb": 2.3
    }
  }
}
```

## 📊 Анализ трендов

### Анализ одной персоны - Базовый

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Elon Musk"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Анализ одной персоны - Полный

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Elon Musk",
    "geo": "US",
    "timeframe": "today 12-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
{
  "person_name": "Elon Musk",
  "status": "ok",
  "execution_time": 35.84,
  "metrics": {
    "average_interest": 13.25,
    "max_interest": 34,
    "min_interest": 0,
    "trend_direction": "falling",
    "data_points": 12
  },
  "data": [34, 19, 16, 11, 0, 11, 23, 15, 10, 0, 12, 8],
  "error_message": null
}
```

### Анализ российской персоны

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Владимир Путин",
    "geo": "RU",
    "timeframe": "today 3-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Глобальный анализ (без географических ограничений)

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Jeff Bezos",
    "geo": "",
    "timeframe": "today 1-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Анализ за последний час

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Bill Gates",
    "geo": "US",
    "timeframe": "now 1-H"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Анализ за 5 лет

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Mark Zuckerberg",
    "geo": "US",
    "timeframe": "today 5-y"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

## 📦 Пакетный анализ

### Пакетный анализ - Технологические лидеры

```bash
curl -X POST "${BASE_URL}/api/v1/analyze/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "person_names": ["Elon Musk", "Jeff Bezos", "Bill Gates"],
    "geo": "US",
    "timeframe": "today 12-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
[
  {
    "person_name": "Elon Musk",
    "status": "ok",
    "execution_time": 35.2,
    "metrics": {
      "average_interest": 15.5,
      "max_interest": 45,
      "min_interest": 2,
      "trend_direction": "rising",
      "data_points": 12
    },
    "data": [12, 15, 18, 25, 34, 45, 42, 38, 32, 28, 30, 35],
    "error_message": null
  },
  {
    "person_name": "Jeff Bezos",
    "status": "ok",
    "execution_time": 42.8,
    "metrics": {
      "average_interest": 8.3,
      "max_interest": 22,
      "min_interest": 0,
      "trend_direction": "stable",
      "data_points": 12
    },
    "data": [8, 12, 6, 15, 22, 18, 5, 9, 11, 7, 4, 12],
    "error_message": null
  }
]
```

### Пакетный анализ - Российские политики

```bash
curl -X POST "${BASE_URL}/api/v1/analyze/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "person_names": ["Владимир Путин", "Михаил Мишустин"],
    "geo": "RU",
    "timeframe": "today 3-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Пакетный анализ - Максимальное количество

```bash
curl -X POST "${BASE_URL}/api/v1/analyze/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "person_names": [
      "Elon Musk", "Jeff Bezos", "Bill Gates", "Tim Cook", "Mark Zuckerberg",
      "Satya Nadella", "Sundar Pichai", "Andy Jassy", "Reed Hastings", "Daniel Ek"
    ],
    "geo": "US",
    "timeframe": "today 12-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

## 🗂️ Управление кэшем

### Очистка всего кэша

```bash
curl -X POST "${BASE_URL}/api/v1/cache/clear" \
  -H "Content-Type: application/json" \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
{
  "message": "Кэш успешно очищен",
  "status": "ok"
}
```

### Очистка истекших записей

```bash
curl -X POST "${BASE_URL}/api/v1/cache/cleanup" \
  -H "Content-Type: application/json" \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ:**
```json
{
  "message": "Удалено 15 истекших записей",
  "removed_count": 15,
  "status": "ok"
}
```

## ⚠️ Тестирование ошибок

### Валидация - Пустое имя

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "",
    "geo": "US",
    "timeframe": "today 12-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ (422):**
```json
{
  "detail": [
    {
      "type": "value_error",
      "loc": ["body", "person_name"],
      "msg": "Имя персоны не может быть пустым",
      "input": ""
    }
  ]
}
```

### Валидация - Неверный geo код

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Test Person",
    "geo": "INVALID",
    "timeframe": "today 12-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Валидация - Неверный timeframe

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{
    "person_name": "Test Person",
    "geo": "US",
    "timeframe": "invalid_timeframe"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

### Превышение лимита в пакетном запросе

```bash
curl -X POST "${BASE_URL}/api/v1/analyze/batch" \
  -H "Content-Type: application/json" \
  -d '{
    "person_names": [
      "Person 1", "Person 2", "Person 3", "Person 4", "Person 5",
      "Person 6", "Person 7", "Person 8", "Person 9", "Person 10",
      "Person 11", "Person 12"
    ],
    "geo": "US",
    "timeframe": "today 12-m"
  }' \
  -w "\nTime: %{time_total}s\nStatus: %{http_code}\n"
```

**Ожидаемый ответ (400):**
```json
{
  "error": true,
  "message": "Максимум 10 персон за один запрос",
  "status_code": 400,
  "timestamp": 1647875400.0
}
```

## 🚀 Скрипты автоматизации

### Скрипт массового тестирования

Создайте файл `test_api.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"

echo "=== Тестирование API Тренд-Анализатора ==="

# Health check
echo "1. Health Check..."
curl -s -X GET "${BASE_URL}/api/v1/health" | jq '.status'

# Single analysis
echo "2. Анализ одной персоны..."
curl -s -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk", "geo": "US", "timeframe": "today 1-m"}' | \
  jq '.status, .execution_time'

# Batch analysis
echo "3. Пакетный анализ..."
curl -s -X POST "${BASE_URL}/api/v1/analyze/batch" \
  -H "Content-Type: application/json" \
  -d '{"person_names": ["Elon Musk", "Jeff Bezos"], "geo": "US", "timeframe": "today 1-m"}' | \
  jq 'length'

echo "=== Тестирование завершено ==="
```

Сделайте скрипт исполняемым и запустите:

```bash
chmod +x test_api.sh
./test_api.sh
```

### Скрипт проверки производительности

Создайте файл `performance_test.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"
PERSON_NAME="Elon Musk"

echo "=== Тест производительности ==="

for i in {1..5}; do
  echo "Тест $i/5..."
  time curl -s -X POST "${BASE_URL}/api/v1/analyze" \
    -H "Content-Type: application/json" \
    -d "{\"person_name\": \"${PERSON_NAME}\", \"geo\": \"US\", \"timeframe\": \"today 1-m\"}" > /dev/null
done

echo "=== Тест завершен ==="
```

### Мониторинг в реальном времени

Создайте файл `monitor.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000"

echo "=== Мониторинг API ==="

while true; do
  clear
  echo "Время: $(date)"
  echo "=============================="
  
  # Health check
  health_status=$(curl -s -X GET "${BASE_URL}/api/v1/health" | jq -r '.status // "error"')
  echo "Health: $health_status"
  
  # Status info
  uptime=$(curl -s -X GET "${BASE_URL}/api/v1/status" | jq -r '.uptime // 0')
  echo "Uptime: ${uptime}s"
  
  # Cache stats
  cache_entries=$(curl -s -X GET "${BASE_URL}/api/v1/status" | jq -r '.limits.cache_stats.entries // 0')
  echo "Cache entries: $cache_entries"
  
  sleep 10
done
```

## 📝 Полезные команды

### Красивый вывод JSON

```bash
curl -s -X GET "${BASE_URL}/api/v1/health" | jq '.'
```

### Сохранение ответа в файл

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk", "geo": "US", "timeframe": "today 12-m"}' \
  -o elon_musk_analysis.json
```

### Измерение времени выполнения

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk"}' \
  -w "Total time: %{time_total}s\nResponse time: %{time_starttransfer}s\n"
```

### Отправка с переменными

```bash
PERSON_NAME="Bill Gates"
GEO_CODE="US"
TIMEFRAME="today 3-m"

curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d "{
    \"person_name\": \"${PERSON_NAME}\",
    \"geo\": \"${GEO_CODE}\",
    \"timeframe\": \"${TIMEFRAME}\"
  }"
```

## 🔒 Безопасность

### С авторизацией (если добавлена)

```bash
# Если добавлена авторизация по API ключу
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{"person_name": "Elon Musk"}'
```

### С Basic Auth (если добавлена)

```bash
curl -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -u "username:password" \
  -d '{"person_name": "Elon Musk"}'
```

## 📊 Анализ результатов

### Извлечение конкретных данных

```bash
# Получить только статус анализа
curl -s -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk"}' | jq -r '.status'

# Получить время выполнения
curl -s -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk"}' | jq -r '.execution_time'

# Получить направление тренда
curl -s -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk"}' | jq -r '.metrics.trend_direction'

# Получить средний индекс популярности
curl -s -X POST "${BASE_URL}/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk"}' | jq -r '.metrics.average_interest'
```

---

**Примечания:**
- Все запросы поддерживают CORS для интеграции с веб-приложениями
- Время выполнения анализа: 30-60 секунд на персону
- Результаты кэшируются для повышения производительности
- Максимум 10 персон в пакетном запросе
- API возвращает подробные сообщения об ошибках для отладки
