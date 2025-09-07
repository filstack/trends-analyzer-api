# 🚀 Простое развертывание на Ubuntu + 24/7 режим

**Вариант 2: Python + системный Chrome + systemd для автозапуска**

---

## 📋 Шаг 1: Подготовка Ubuntu сервера

### 1.1 Обновляем систему
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3 python3-pip python3-venv git curl wget
```

### 1.2 Устанавливаем Google Chrome
```bash
# Добавляем репозиторий Google
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" | sudo tee /etc/apt/sources.list.d/google-chrome.list

# Устанавливаем Chrome
sudo apt update
sudo apt install -y google-chrome-stable

# Проверяем установку
google-chrome --version
```

### 1.3 Устанавливаем дополнительные зависимости для headless режима
```bash
sudo apt install -y xvfb fonts-liberation libatk-bridge2.0-0 libatk1.0-0 libatspi2.0-0 libcups2 libdrm2 libgtk-3-0 libnspr4 libnss3 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 xdg-utils
```

---

## 📦 Шаг 2: Установка проекта

### 2.1 Создаем пользователя для сервиса (рекомендуется)
```bash
sudo adduser --system --group --home /opt/trends-analyzer trends
sudo su - trends
```

### 2.2 Клонируем проект
```bash
cd /opt/trends-analyzer
git clone <ваш-репозиторий> .
# или скачиваем архив и распаковываем
```

### 2.3 Создаем виртуальное окружение
```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2.4 Проверяем работу
```bash
# Тестовый запуск
python run_api.py
```

**Должно показать:** `INFO: Uvicorn running on http://0.0.0.0:8000`

Остановить: `Ctrl+C`

---

## 🔧 Шаг 3: Настройка для 24/7 работы

### 3.1 Создаем systemd service файл
```bash
sudo nano /etc/systemd/system/trends-analyzer.service
```

**Содержимое файла:**
```ini
[Unit]
Description=Trends Analyzer API
After=network.target

[Service]
Type=simple
User=trends
Group=trends
WorkingDirectory=/opt/trends-analyzer
Environment=PATH=/opt/trends-analyzer/venv/bin
Environment=DISPLAY=:99
ExecStartPre=/usr/bin/Xvfb :99 -screen 0 1920x1080x24 -ac +extension GLX +render -noreset &
ExecStart=/opt/trends-analyzer/venv/bin/python run_api.py
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

### 3.2 Включаем и запускаем сервис
```bash
# Перезагружаем systemd
sudo systemctl daemon-reload

# Включаем автозапуск
sudo systemctl enable trends-analyzer

# Запускаем сервис
sudo systemctl start trends-analyzer

# Проверяем статус
sudo systemctl status trends-analyzer
```

### 3.3 Проверяем работу
```bash
# Проверяем, что API отвечает
curl http://localhost:8000/api/v1/health

# Смотрим логи
sudo journalctl -u trends-analyzer -f
```

---

## 🌐 Шаг 4: Настройка доступа извне

### 4.1 Открываем порт в файрволе
```bash
sudo ufw allow 8000/tcp
sudo ufw status
```

### 4.2 Проверяем доступность с другого компьютера
```bash
# С вашего компьютера
curl http://ВАШ-СЕРВЕР-IP:8000/api/v1/health
```

---

## 🔌 Шаг 5: Интеграция с n8n

### 5.1 В n8n добавляем HTTP Request Node:
- **Method:** `POST`
- **URL:** `http://ВАШ-СЕРВЕР-IP:8000/api/v1/analyze`
- **Headers:** `Content-Type: application/json`
- **Body:**
```json
{
  "person_name": "Elon Musk",
  "geo": "US",
  "timeframe": "today 12-m"
}
```

### 5.2 Тестируем workflow:
Должен вернуть данные за ~30-60 секунд.

---

## 🔧 Управление сервисом

### Команды systemd:
```bash
# Запустить
sudo systemctl start trends-analyzer

# Остановить
sudo systemctl stop trends-analyzer

# Перезапустить
sudo systemctl restart trends-analyzer

# Статус
sudo systemctl status trends-analyzer

# Логи (последние)
sudo journalctl -u trends-analyzer --no-pager

# Логи (в реальном времени)
sudo journalctl -u trends-analyzer -f
```

### Обновление кода:
```bash
# Переходим к пользователю trends
sudo su - trends
cd /opt/trends-analyzer

# Скачиваем обновления
git pull origin main

# Обновляем зависимости (если нужно)
source venv/bin/activate
pip install -r requirements.txt

# Перезапускаем сервис
exit
sudo systemctl restart trends-analyzer
```

---

## 🛡️ Мониторинг и безопасность

### Автоматическая проверка работы:
```bash
# Создаем скрипт проверки
sudo nano /opt/trends-analyzer/health_check.sh
```

**Содержимое:**
```bash
#!/bin/bash
if ! curl -f http://localhost:8000/api/v1/health > /dev/null 2>&1; then
    echo "API is down, restarting service..."
    systemctl restart trends-analyzer
    echo "Service restarted at $(date)" >> /var/log/trends-analyzer-restart.log
fi
```

```bash
# Делаем исполняемым
sudo chmod +x /opt/trends-analyzer/health_check.sh

# Добавляем в cron (каждые 5 минут)
sudo crontab -e
```

**Добавить строку:**
```
*/5 * * * * /opt/trends-analyzer/health_check.sh
```

---

## ✅ Чек-лист готовности:

- [ ] Chrome установлен: `google-chrome --version`
- [ ] Python проект работает: `curl http://localhost:8000/api/v1/health`
- [ ] Systemd сервис активен: `sudo systemctl status trends-analyzer`
- [ ] Порт открыт: `sudo ufw status`
- [ ] API доступен извне: `curl http://СЕРВЕР-IP:8000/api/v1/health`
- [ ] n8n workflow настроен и тестирован
- [ ] Мониторинг работает: логи в `journalctl`

---

## 🎯 Результат:

**✅ API работает 24/7 на `http://ВАШ-СЕРВЕР-IP:8000`**
**✅ Автоматический перезапуск при сбоях**
**✅ Логирование через systemd**
**✅ Готов к использованию из n8n**

**Время развертывания: ~20-30 минут**
