# 🚀 Руководство по развертыванию на Ubuntu + n8n интеграция

Полное пошаговое руководство для развертывания Персонального Тренд-Анализатора на Ubuntu сервере и интеграции с n8n.

---

## 📋 Предварительные требования

### 🖥️ Сервер Ubuntu
- **Ubuntu 20.04+** (рекомендуется 22.04 LTS)
- **2+ CPU cores** (рекомендуется 4)
- **4+ GB RAM** (рекомендуется 8GB)
- **20+ GB свободного места**
- **Интернет соединение**

### 🔧 Необходимые права
- `sudo` доступ на сервере
- Возможность открывать порты (8000, 80, 443)

---

## 🏗️ Этап 1: Подготовка Ubuntu сервера

### 1.1 Обновление системы
```bash
# Обновляем пакеты
sudo apt update && sudo apt upgrade -y

# Устанавливаем базовые утилиты
sudo apt install -y curl wget git unzip htop nano
```

### 1.2 Установка Docker и Docker Compose
```bash
# Удаляем старые версии (если есть)
sudo apt remove docker docker-engine docker.io containerd runc

# Устанавливаем зависимости
sudo apt install -y apt-transport-https ca-certificates gnupg lsb-release

# Добавляем официальный GPG ключ Docker
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Добавляем репозиторий Docker
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Устанавливаем Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Добавляем пользователя в группу docker
sudo usermod -aG docker $USER

# Перезагружаемся для применения изменений группы
echo "⚠️  Выполните: newgrp docker или перезайдите в систему"
```

### 1.3 Проверка установки Docker
```bash
# Проверяем версию Docker
docker --version
docker compose version

# Тестовый запуск
docker run hello-world
```

---

## 📦 Этап 2: Развертывание Тренд-Анализатора

### 2.1 Клонирование проекта
```bash
# Переходим в домашнюю директорию
cd ~

# Клонируем проект (замените на ваш репозиторий)
git clone https://github.com/your-username/trends-analyzer.git
cd trends-analyzer

# Или скачиваем архив проекта
# wget https://github.com/your-username/trends-analyzer/archive/main.zip
# unzip main.zip && cd trends-analyzer-main
```

### 2.2 Настройка переменных окружения
```bash
# Создаем файл с переменными окружения
nano .env.production
```

**Содержимое `.env.production`:**
```bash
# Режим работы
ENV=production
DEBUG=false
LOG_LEVEL=INFO

# Настройки API
APP_HOST=0.0.0.0
APP_PORT=8000
ALLOWED_ORIGINS=http://your-n8n-domain.com,http://localhost:5678

# Настройки Chrome для production
DISPLAY=:99
CHROME_OPTS=--headless --no-sandbox --disable-dev-shm-usage --disable-gpu --window-size=1920,1080 --disable-web-security --allow-running-insecure-content

# Настройки Google Trends
TRENDS_TIMEOUT=60
TRENDS_RETRY_ATTEMPTS=3
TRENDS_RETRY_DELAY=5

# Безопасность (опционально)
# API_KEY=your-secret-api-key
```

### 2.3 Запуск через Docker Compose (Production)
```bash
# Запускаем в production режиме
docker compose -f docker-compose.prod.yml up -d

# Проверяем статус
docker compose -f docker-compose.prod.yml ps

# Проверяем логи
docker compose -f docker-compose.prod.yml logs -f trends-analyzer
```

### 2.4 Проверка работоспособности
```bash
# Проверяем health check
curl http://localhost:8000/api/v1/health

# Тестируем анализ
curl -X POST "http://localhost:8000/api/v1/analyze" \
  -H "Content-Type: application/json" \
  -d '{"person_name": "Elon Musk", "geo": "US", "timeframe": "today 1-m"}'
```

**Ожидаемый ответ:**
```json
{
  "person_name": "Elon Musk",
  "status": "ok",
  "execution_time": 45.2,
  "metrics": {
    "average_interest": 65.4,
    "max_interest": 92,
    "min_interest": 34,
    "trend_direction": "rising",
    "data_points": 12
  },
  "data": [45, 52, 67, 78, 85, 92, 88, 76, 65, 58, 62, 71]
}
```

---

## 🌐 Этап 3: Настройка Nginx (опционально, для production)

### 3.1 Установка Nginx
```bash
sudo apt install -y nginx
sudo systemctl enable nginx
sudo systemctl start nginx
```

### 3.2 Настройка reverse proxy
```bash
# Создаем конфигурацию для нашего API
sudo nano /etc/nginx/sites-available/trends-analyzer
```

**Содержимое конфигурации:**
```nginx
server {
    listen 80;
    server_name your-domain.com;  # Замените на ваш домен

    # Логи
    access_log /var/log/nginx/trends-analyzer.access.log;
    error_log /var/log/nginx/trends-analyzer.error.log;

    # Основной прокси
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # Таймауты для длительных запросов
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 120s;
    }

    # Health check endpoint
    location /health {
        proxy_pass http://127.0.0.1:8000/api/v1/health;
        proxy_set_header Host $host;
    }

    # Статические файлы (если нужны)
    location /static/ {
        alias /path/to/static/files/;
        expires 30d;
    }
}
```

### 3.3 Активация конфигурации
```bash
# Создаем символическую ссылку
sudo ln -s /etc/nginx/sites-available/trends-analyzer /etc/nginx/sites-enabled/

# Проверяем конфигурацию
sudo nginx -t

# Перезагружаем Nginx
sudo systemctl reload nginx
```

### 3.4 Настройка SSL с Let's Encrypt (опционально)
```bash
# Устанавливаем Certbot
sudo apt install -y certbot python3-certbot-nginx

# Получаем SSL сертификат
sudo certbot --nginx -d your-domain.com

# Проверяем автообновление
sudo certbot renew --dry-run
```

---

## 🔌 Этап 4: Интеграция с n8n

### 4.1 Основной HTTP Request Node

1. **Добавьте HTTP Request Node** в ваш n8n workflow
2. **Настройте параметры:**

```
Method: POST
URL: http://your-server:8000/api/v1/analyze
Headers: 
  Content-Type: application/json
```

3. **Body (JSON):**
```json
{
  "person_name": "{{ $json.personName }}",
  "geo": "{{ $json.geo || 'US' }}",
  "timeframe": "{{ $json.timeframe || 'today 12-m' }}"
}
```

### 4.2 Пример workflow: Анализ одной персоны

**Структура workflow:**
```
[Webhook/Manual Trigger] → [HTTP Request] → [Process Response]
```

**1. Manual Trigger Node:**
```json
{
  "personName": "Elon Musk",
  "geo": "US",
  "timeframe": "today 1-m"
}
```

**2. HTTP Request Node (как выше)**

**3. Function Node для обработки ответа:**
```javascript
// Обработка ответа от API
const response = $input.first().json;

if (response.status === 'ok') {
  return {
    json: {
      person: response.person_name,
      success: true,
      avgInterest: response.metrics.average_interest,
      trend: response.metrics.trend_direction,
      maxInterest: response.metrics.max_interest,
      executionTime: response.execution_time,
      dataPoints: response.data.length,
      rawData: response.data
    }
  };
} else {
  return {
    json: {
      person: response.person_name,
      success: false,
      error: response.error_message,
      executionTime: response.execution_time
    }
  };
}
```

### 4.3 Пример workflow: Пакетный анализ

**1. Manual Trigger Node:**
```json
{
  "persons": ["Elon Musk", "Jeff Bezos", "Bill Gates"],
  "geo": "US",
  "timeframe": "today 3-m"
}
```

**2. HTTP Request Node:**
```
Method: POST
URL: http://your-server:8000/api/v1/analyze/batch
Body:
{
  "person_names": {{ $json.persons }},
  "geo": "{{ $json.geo }}",
  "timeframe": "{{ $json.timeframe }}"
}
```

**3. Split In Batches Node** для обработки каждого результата

### 4.4 Error Handling в n8n

**Добавьте Error Trigger Node:**
```javascript
// Обработка ошибок API
const error = $input.first().json;

return {
  json: {
    errorType: 'API_ERROR',
    message: error.message || 'Unknown error',
    statusCode: error.status_code || 500,
    timestamp: new Date().toISOString(),
    originalRequest: $('HTTP Request').first().json
  }
};
```

### 4.5 Готовый workflow JSON для импорта

```json
{
  "name": "Trends Analyzer - Basic",
  "nodes": [
    {
      "parameters": {
        "options": {}
      },
      "name": "Manual Trigger",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [240, 300],
      "id": "manual-trigger"
    },
    {
      "parameters": {
        "url": "http://your-server:8000/api/v1/analyze",
        "options": {
          "timeout": 120000
        },
        "bodyParametersUi": {
          "parameter": [
            {
              "name": "person_name",
              "value": "={{ $json.personName }}"
            },
            {
              "name": "geo", 
              "value": "={{ $json.geo || 'US' }}"
            },
            {
              "name": "timeframe",
              "value": "={{ $json.timeframe || 'today 12-m' }}"
            }
          ]
        }
      },
      "name": "Analyze Person",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.1,
      "position": [440, 300],
      "id": "http-request"
    }
  ],
  "connections": {
    "Manual Trigger": {
      "main": [
        [
          {
            "node": "Analyze Person",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  }
}
```

---

## 🔧 Этап 5: Мониторинг и обслуживание

### 5.1 Мониторинг контейнера
```bash
# Проверка статуса
docker compose -f docker-compose.prod.yml ps

# Мониторинг ресурсов
docker stats trends-analyzer-prod

# Просмотр логов
docker compose -f docker-compose.prod.yml logs -f --tail=100
```

### 5.2 Health checks
```bash
# Автоматическая проверка каждые 5 минут
echo "*/5 * * * * curl -f http://localhost:8000/api/v1/health || echo 'API DOWN' | mail admin@yoursite.com" | crontab -
```

### 5.3 Управление логами
```bash
# Ротация логов Docker
sudo nano /etc/docker/daemon.json
```

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

### 5.4 Backup и восстановление
```bash
# Backup конфигурации
tar -czf trends-analyzer-backup-$(date +%Y%m%d).tar.gz \
  docker-compose.prod.yml .env.production logs/

# Остановка сервиса
docker compose -f docker-compose.prod.yml down

# Обновление кода
git pull origin main

# Перезапуск с новым кодом
docker compose -f docker-compose.prod.yml up -d --build
```

---

## 🚨 Решение проблем

### Проблема: API не отвечает
```bash
# Проверяем статус контейнера
docker compose -f docker-compose.prod.yml ps

# Проверяем логи
docker compose -f docker-compose.prod.yml logs trends-analyzer

# Перезапускаем сервис
docker compose -f docker-compose.prod.yml restart trends-analyzer
```

### Проблема: Chrome не запускается
```bash
# Проверяем наличие необходимых пакетов
docker exec trends-analyzer-prod google-chrome --version

# Увеличиваем память для /dev/shm
docker run --shm-size=2g your-image

# Или в docker-compose.yml:
shm_size: 2gb
```

### Проблема: n8n не может подключиться
```bash
# Проверяем порты
netstat -tlnp | grep 8000

# Проверяем firewall
sudo ufw status
sudo ufw allow 8000/tcp

# Проверяем CORS настройки в .env.production
ALLOWED_ORIGINS=http://your-n8n-domain.com
```

---

## 🎯 Быстрый чек-лист развертывания

### ✅ Подготовка сервера
- [ ] Ubuntu 20.04+ установлен
- [ ] Docker и Docker Compose установлены
- [ ] Пользователь добавлен в группу docker
- [ ] Порты 8000 (и 80/443 для nginx) открыты

### ✅ Развертывание приложения  
- [ ] Проект клонирован на сервер
- [ ] .env.production настроен
- [ ] Docker контейнер запущен: `docker compose -f docker-compose.prod.yml up -d`
- [ ] Health check работает: `curl http://localhost:8000/api/v1/health`

### ✅ n8n интеграция
- [ ] HTTP Request Node настроен с URL: `http://your-server:8000/api/v1/analyze`
- [ ] Headers: `Content-Type: application/json`
- [ ] Body содержит: `{"person_name": "Test Person"}`
- [ ] Workflow тестирован и работает

### ✅ Production (опционально)
- [ ] Nginx установлен и настроен
- [ ] SSL сертификат настроен (Let's Encrypt)
- [ ] Мониторинг и логирование настроено
- [ ] Backup стратегия реализована

---

**🎉 Готово! Ваш Тренд-Анализатор работает на Ubuntu и готов к использованию с n8n!**

**API доступен по адресу:** `http://your-server:8000`  
**Swagger документация:** `http://your-server:8000/docs`
