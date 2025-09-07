# 🚀 Персональный Тренд-Анализатор

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)
![Docker](https://img.shields.io/badge/docker-ready-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Production](https://img.shields.io/badge/production-ready-brightgreen.svg)

**Высокопроизводительный REST API для анализа трендов популярности персон через Google Trends**

Специально оптимизирован для интеграции с automation платформами (n8n, Zapier) и готов к production развертыванию.

## ✨ Ключевые особенности

- ⚡ **Быстрая обработка**: 30-60 секунд на персону (vs 10-20 минут стандартными методами)
- 🤖 **Обход защит Google**: Использует undetected-chromedriver для стабильной работы
- 🌐 **REST API**: Полноценный FastAPI с Swagger документацией
- 🐳 **Docker Ready**: Готов к развертыванию в production
- 🔄 **n8n Integration**: Специально оптимизирован для automation workflows
- 💾 **Smart Caching**: In-memory кэширование с TTL для оптимизации производительности

## 🚀 Быстрый старт

### Docker (рекомендуемый способ)

```bash
# Клонируйте репозиторий
git clone https://github.com/yourusername/personal-trends-analyzer.git
cd personal-trends-analyzer

# Запустите с Docker
docker-compose up -d

# API доступен на http://localhost:8000
# Swagger UI: http://localhost:8000/docs
```

### Локальная установка

```bash
# Создайте виртуальное окружение
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/macOS

# Установите зависимости
pip install -r requirements.txt

# Запустите API
python run_api.py
```

## 📚 API Документация

### Основные эндпоинты

#### Анализ одной персоны
```http
POST /api/v1/analyze
Content-Type: application/json

{
  "person_name": "Elon Musk",
  "geo": "US",
  "timeframe": "today 1-m"
}
```

#### Пакетный анализ
```http
POST /api/v1/analyze/batch
Content-Type: application/json

{
  "person_names": ["Elon Musk", "Mark Zuckerberg"],
  "geo": "US",
  "timeframe": "today 3-m"
}
```

#### Проверка состояния
```http
GET /api/v1/health
```

### Пример ответа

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

## 🔌 Интеграция с n8n

### HTTP Request Node конфигурация:
- **Method**: POST
- **URL**: `http://your-server:8000/api/v1/analyze`
- **Body**: `{"person_name": "{{$json.name}}", "geo": "US"}`
- **Headers**: `Content-Type: application/json`

Подробные примеры workflows доступны в папке `docs/api/`.

## 🏗️ Архитектура

```
app/
├── api/main.py              # FastAPI приложение
├── models/                  # Pydantic модели
│   ├── request.py          # Модели запросов
│   └── response.py         # Модели ответов
├── services/
│   └── fast_trends_service.py  # Google Trends сервис
├── utils/
│   ├── cache.py            # Кэширование
│   └── constants.py        # Константы
└── config.py               # Конфигурация

docker/                     # Docker конфигурация
docs/                       # Документация
├── api/                    # API примеры
└── roadmap.md             # План развития
```

## 🛡️ Production готовность

### ✅ Implemented Features
- [x] Retry механизмы с экспоненциальной задержкой
- [x] Structured логирование
- [x] Health checks и мониторинг
- [x] Error handling с HTTP статус кодами
- [x] In-memory кэширование с TTL
- [x] Валидация входных данных
- [x] Resource cleanup
- [x] Docker контейнеризация
- [x] CORS настройки для security

### 📊 Производительность
- **Время отклика**: 30-60 секунд на персону
- **Retry**: 3 попытки с экспоненциальным backoff
- **Кэширование**: 1 час TTL для результатов
- **Memory usage**: ~512MB базовое потребление

## 🔧 Конфигурация

### Environment Variables

```bash
# API настройки
CORS_ORIGINS=http://localhost:3000,https://yourdomain.com
API_TIMEOUT=60

# Chrome настройки  
CHROME_TIMEOUT=30
USER_AGENT_ROTATION=true

# Кэширование
CACHE_TTL=3600
CACHE_MAX_SIZE=1000
```

## 📖 Документация

- [**API Reference**](docs/api/README.md) - Полное описание всех эндпоинтов
- [**Deployment Guide**](docs/DEPLOYMENT_GUIDE.md) - Пошаговое развертывание
- [**Integration Examples**](docs/api/integration_guides.md) - Примеры для различных платформ
- [**Project Roadmap**](docs/roadmap.md) - План развития проекта

## 🐳 Production Deployment

### Ubuntu VPS
```bash
# Клонируйте и запустите
git clone https://github.com/yourusername/personal-trends-analyzer.git
cd personal-trends-analyzer

# Production режим
docker-compose -f docker-compose.prod.yml up -d

# Настройте nginx proxy (опционально)
cp docker/nginx/nginx.conf /etc/nginx/sites-available/trends-analyzer
```

### Мониторинг
- Health endpoint: `GET /api/v1/health`
- Metrics endpoint: `GET /api/v1/status`
- Docker healthcheck каждые 30 секунд
- Structured JSON логи в `logs/`

## 🤝 Contributing

1. Fork репозиторий
2. Создайте feature branch (`git checkout -b feature/amazing-feature`)
3. Commit изменения (`git commit -m 'Add amazing feature'`)
4. Push в branch (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📄 License

Этот проект распространяется под лицензией MIT. Подробности в файле [LICENSE](LICENSE).

## 📞 Support

- 📖 [Документация](docs/)
- 🐛 [Issue Tracker](https://github.com/yourusername/personal-trends-analyzer/issues)
- 💬 [Discussions](https://github.com/yourusername/personal-trends-analyzer/discussions)

## 🌟 Acknowledgments

- [pytrends](https://github.com/GeneralMills/pytrends) за inspiration
- [undetected-chromedriver](https://github.com/ultrafunkamsterdam/undetected-chromedriver) за обход защит
- [FastAPI](https://fastapi.tiangolo.com/) за отличный фреймворк

---

<div align="center">
  <b>⭐ Поставьте звезду, если проект оказался полезным!</b>
</div>