# 📚 Документация проекта

Добро пожаловать в центральную документацию Персонального Тренд-Анализатора!

## 📁 Структура документации

### 🚀 [API Документация](./api/)
Полная документация REST API включая:
- **[OpenAPI спецификация](./api/openapi.yaml)** — формальное описание API
- **[Postman коллекция](./api/postman_collection.json)** — готовые тесты
- **[cURL примеры](./api/curl_examples.md)** — примеры запросов из командной строки
- **[Интеграционные гайды](./api/integration_guides.md)** — подключение к различным платформам
- **[API README](./api/README.md)** — полное руководство по API

### 📋 [Roadmap](./roadmap.md) 
План развития проекта с отметками выполненных этапов

## 🎯 Быстрые ссылки

### Для разработчиков
- [Swagger UI](http://localhost:8000/docs) — интерактивная документация API
- [ReDoc](http://localhost:8000/redoc) — альтернативная документация
- [Postman Collection](./api/postman_collection.json) — импорт в Postman

### Для интеграторов
- [n8n Integration](./api/integration_guides.md#n8n-workflow-integration)
- [Python Client](./api/integration_guides.md#python-client)
- [JavaScript Client](./api/integration_guides.md#javascriptnodejs-client)

### Для администраторов
- [cURL Examples](./api/curl_examples.md) — тестирование и мониторинг
- [Deployment Guide](./roadmap.md#73-развертывание-инструкции) — развертывание
- [Health Checks](./api/curl_examples.md#мониторинг)

## 📖 Быстрый старт

1. **Запустите API**: `python run_api.py`
2. **Откройте Swagger**: http://localhost:8000/docs
3. **Попробуйте запрос**:
   ```bash
   curl -X POST "http://localhost:8000/api/v1/analyze" \
     -H "Content-Type: application/json" \
     -d '{"person_name": "Elon Musk"}'
   ```

## 🔄 Обновления документации

Документация автоматически обновляется при изменениях в коде. Последние изменения всегда доступны в:
- `/docs` эндпоинте API (Swagger UI)
- Файлах в директории `docs/`

---

**Поддержка**: Если что-то неясно, создайте [issue](https://github.com/your-repo/issues) или обратитесь к команде разработки.
