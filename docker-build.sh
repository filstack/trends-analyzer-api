#!/bin/bash

# ==============================================
# СКРИПТ СБОРКИ DOCKER ОБРАЗА
# Trends Analyzer Build Script
# ==============================================

set -e  # Остановить при ошибке

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Функция для логирования
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

error() {
    echo -e "${RED}[ERROR] $1${NC}"
    exit 1
}

warn() {
    echo -e "${YELLOW}[WARNING] $1${NC}"
}

info() {
    echo -e "${BLUE}[INFO] $1${NC}"
}

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    error "Docker не установлен. Установите Docker перед запуском."
fi

# Переменные
IMAGE_NAME="trends-analyzer"
VERSION=${1:-"latest"}
BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ')
GIT_COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "unknown")

log "=== НАЧАЛО СБОРКИ TRENDS ANALYZER ==="
info "Образ: $IMAGE_NAME:$VERSION"
info "Дата сборки: $BUILD_DATE"
info "Git commit: $GIT_COMMIT"

# Очистка старых образов (опционально)
read -p "Очистить старые образы $IMAGE_NAME? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    log "Очистка старых образов..."
    docker images --format "table {{.Repository}}:{{.Tag}}" | grep "$IMAGE_NAME" | xargs -r docker rmi || warn "Не удалось удалить некоторые образы"
fi

# Сборка образа
log "Начало сборки Docker образа..."
docker build \
    --build-arg BUILD_DATE="$BUILD_DATE" \
    --build-arg GIT_COMMIT="$GIT_COMMIT" \
    --build-arg VERSION="$VERSION" \
    --tag "$IMAGE_NAME:$VERSION" \
    --tag "$IMAGE_NAME:latest" \
    --progress=plain \
    .

if [ $? -eq 0 ]; then
    log "✅ Образ успешно собран: $IMAGE_NAME:$VERSION"
else
    error "❌ Ошибка при сборке образа"
fi

# Информация об образе
log "Информация об образе:"
docker images | grep "$IMAGE_NAME"

# Проверка безопасности (если установлен dive)
if command -v dive &> /dev/null; then
    info "Анализ слоев образа с помощью dive..."
    dive "$IMAGE_NAME:$VERSION"
else
    warn "Установите 'dive' для анализа слоев образа: https://github.com/wagoodman/dive"
fi

# Тестирование образа
log "Быстрый тест образа..."
docker run --rm --name trends-test "$IMAGE_NAME:$VERSION" python -c "
import sys
print(f'Python версия: {sys.version}')

# Проверка импортов
try:
    import fastapi
    print(f'FastAPI: {fastapi.__version__}')
except ImportError as e:
    print(f'Ошибка FastAPI: {e}')
    sys.exit(1)

try:
    import selenium
    print(f'Selenium: {selenium.__version__}')
except ImportError as e:
    print(f'Ошибка Selenium: {e}')
    sys.exit(1)

try:
    import undetected_chromedriver
    print('undetected-chromedriver: OK')
except ImportError as e:
    print(f'Ошибка undetected-chromedriver: {e}')
    sys.exit(1)

print('✅ Все зависимости проверены')
"

if [ $? -eq 0 ]; then
    log "✅ Тест образа прошел успешно"
else
    error "❌ Тест образа не прошел"
fi

log "=== СБОРКА ЗАВЕРШЕНА ==="
info "Для запуска контейнера используйте:"
echo "  docker run -p 8000:8000 $IMAGE_NAME:$VERSION"
echo "  или"
echo "  docker-compose up"
