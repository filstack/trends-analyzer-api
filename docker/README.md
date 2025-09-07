# 🐳 Docker развертывание Trends Analyzer

## Быстрый старт

### 1. Сборка образа
```bash
# Сборка образа
./docker-build.sh

# Или вручную
docker build -t trends-analyzer .
```

### 2. Запуск с docker-compose (рекомендуется)
```bash
# Разработка
docker-compose up -d

# Production
docker-compose -f docker-compose.prod.yml up -d
```

### 3. Запуск с docker run
```bash
# Разработка
./docker-run.sh development

# Production
./docker-run.sh production
```

## Структура файлов

```
docker/
├── nginx/
│   └── nginx.conf          # Конфигурация Nginx для production
├── README.md               # Эта документация
Dockerfile                  # Основной Dockerfile
docker-compose.yml          # Development окружение
docker-compose.prod.yml     # Production окружение
docker-build.sh            # Скрипт сборки образа
docker-run.sh              # Скрипт запуска контейнера
.dockerignore              # Исключения для Docker
.env.example               # Пример переменных окружения
.env.development           # Development настройки
.env.production            # Production настройки
```

## Переменные окружения

### Основные настройки
- `ENV` - Режим работы (development/production/testing)
- `DEBUG` - Включить debug режим
- `LOG_LEVEL` - Уровень логирования (DEBUG/INFO/WARNING/ERROR)

### FastAPI
- `APP_HOST` - Хост для привязки (0.0.0.0)
- `APP_PORT` - Порт приложения (8000)
- `WORKERS` - Количество uvicorn workers

### Chrome/Selenium
- `CHROME_OPTS` - Опции для Chrome браузера
- `TRENDS_TIMEOUT` - Таймаут для запросов (секунды)
- `TRENDS_RETRY_ATTEMPTS` - Количество повторных попыток

## Режимы запуска

### Development
```bash
docker-compose up -d
```
- Порт: 8000
- Debug режим включен
- Автоматическая перезагрузка кода
- Подробное логирование

### Production
```bash
docker-compose -f docker-compose.prod.yml up -d
```
- Порт: 80
- Оптимизированная производительность
- Несколько worker процессов
- Nginx reverse proxy (опционально)

## Volumes

### Development
- `./logs:/app/logs` - Логи приложения
- `./cache:/app/cache` - Кэш Chrome
- `./app:/app/app:ro` - Код приложения (read-only)

### Production
- `/var/log/trends-analyzer:/app/logs` - Persistent логи
- `/var/cache/trends-analyzer:/app/cache` - Persistent кэш
- `chrome-user-data-prod` - Named volume для Chrome

## Health Check

Контейнер включает health check:
```bash
curl http://localhost:8000/api/v1/health
```

Статусы:
- `healthy` - Контейнер работает нормально
- `unhealthy` - Есть проблемы
- `starting` - Контейнер запускается

## Мониторинг

### Логи
```bash
# Все логи
docker logs -f trends-analyzer-dev

# Только ошибки
docker logs trends-analyzer-dev 2>&1 | grep ERROR
```

### Метрики контейнера
```bash
# Использование ресурсов
docker stats trends-analyzer-dev

# Процессы внутри контейнера
docker exec trends-analyzer-dev ps aux
```

## Troubleshooting

### Контейнер не запускается
1. Проверьте логи: `docker logs trends-analyzer-dev`
2. Проверьте доступность портов: `netstat -tuln | grep 8000`
3. Убедитесь что Docker daemon запущен

### Chrome не работает в headless режиме
1. Проверьте что установлены все зависимости в Dockerfile
2. Убедитесь что xvfb запущен внутри контейнера
3. Проверьте переменные DISPLAY и CHROME_OPTS

### Медленная работа
1. Увеличьте ресурсы контейнера (CPU/Memory)
2. Проверьте настройки CHROME_OPTS
3. Используйте SSD для Docker volumes

### Ошибки доступа к файлам
1. Проверьте права доступа к volumes
2. Убедитесь что директории существуют на хосте
3. Проверьте SELinux/AppArmor настройки

## Безопасность

### Production рекомендации
1. Запускайте контейнер от непривилегированного пользователя
2. Используйте read-only файловую систему где возможно
3. Ограничьте сетевой доступ через firewalls
4. Регулярно обновляйте базовые образы
5. Сканируйте образы на уязвимости

### Secrets
- Не включайте API ключи в образ
- Используйте Docker secrets или external volumes
- Ротируйте ключи регулярно

## Производительность

### Оптимизация
- Используйте multi-stage build для уменьшения размера
- Настройте правильные лимиты ресурсов
- Используйте volume mount для кэша Chrome
- Настройте log rotation

### Масштабирование
```bash
# Запуск нескольких инстансов
docker-compose up --scale trends-analyzer=3
```

## Ubuntu deployment

### Системные требования
- Ubuntu 20.04+ или 22.04+
- Docker 20.10+
- Docker Compose 2.0+
- Минимум 2GB RAM
- Минимум 10GB свободного места

### Установка на Ubuntu
```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Добавление пользователя в группу docker
sudo usermod -aG docker $USER

# Установка Docker Compose
sudo apt install docker-compose-plugin

# Клонирование проекта
git clone <repository-url>
cd trends-analyzer

# Настройка переменных окружения
cp .env.production .env

# Запуск
docker compose -f docker-compose.prod.yml up -d
```

### Systemd service (опционально)
Создать файл `/etc/systemd/system/trends-analyzer.service`:
```ini
[Unit]
Description=Trends Analyzer Docker Service
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/trends-analyzer
ExecStart=/usr/bin/docker compose -f docker-compose.prod.yml up -d
ExecStop=/usr/bin/docker compose -f docker-compose.prod.yml down
TimeoutStartSec=0

[Install]
WantedBy=multi-user.target
```

Активация:
```bash
sudo systemctl enable trends-analyzer
sudo systemctl start trends-analyzer
```
