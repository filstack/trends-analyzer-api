#!/bin/bash

# ==============================================
# СКРИПТ ЗАПУСКА DOCKER КОНТЕЙНЕРА
# Trends Analyzer Run Script
# ==============================================

set -e

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')] $1${NC}"
}

error() {
    echo -e "${RED}[ERROR] $1${NC}"
    exit 1
}

info() {
    echo -e "${BLUE}[INFO] $1${NC}"
}

# Параметры
MODE=${1:-"development"}
IMAGE_NAME="trends-analyzer"
CONTAINER_NAME="trends-analyzer-${MODE}"

log "=== ЗАПУСК TRENDS ANALYZER ==="
info "Режим: $MODE"
info "Образ: $IMAGE_NAME"
info "Контейнер: $CONTAINER_NAME"

# Проверка наличия образа
if ! docker images | grep -q "$IMAGE_NAME"; then
    error "Образ $IMAGE_NAME не найден. Сначала соберите образ с помощью ./docker-build.sh"
fi

# Остановка и удаление существующего контейнера
if docker ps -a | grep -q "$CONTAINER_NAME"; then
    log "Остановка существующего контейнера..."
    docker stop "$CONTAINER_NAME" || true
    docker rm "$CONTAINER_NAME" || true
fi

# Создание директорий для volumes
log "Создание директорий для volumes..."
mkdir -p logs cache tmp/chrome-user-data

# Запуск в зависимости от режима
case $MODE in
    "development"|"dev")
        log "Запуск в режиме разработки..."
        docker run -d \
            --name "$CONTAINER_NAME" \
            -p 8000:8000 \
            -e ENV=development \
            -e DEBUG=true \
            -e LOG_LEVEL=DEBUG \
            -v "$(pwd)/logs:/app/logs" \
            -v "$(pwd)/cache:/app/cache" \
            -v "$(pwd)/app:/app/app:ro" \
            --restart unless-stopped \
            "$IMAGE_NAME:latest"
        ;;
        
    "production"|"prod")
        log "Запуск в production режиме..."
        docker run -d \
            --name "$CONTAINER_NAME" \
            -p 80:8000 \
            -e ENV=production \
            -e DEBUG=false \
            -e LOG_LEVEL=INFO \
            -e WORKERS=4 \
            -v "$(pwd)/logs:/app/logs" \
            -v "$(pwd)/cache:/app/cache" \
            --restart always \
            --memory=2g \
            --cpus=2.0 \
            "$IMAGE_NAME:latest"
        ;;
        
    "test")
        log "Запуск в тестовом режиме..."
        docker run -d \
            --name "$CONTAINER_NAME" \
            -p 8001:8000 \
            -e ENV=testing \
            -e DEBUG=true \
            -e LOG_LEVEL=DEBUG \
            -v "$(pwd)/logs:/app/logs" \
            "$IMAGE_NAME:latest"
        ;;
        
    *)
        error "Неизвестный режим: $MODE. Используйте: development, production, или test"
        ;;
esac

# Ожидание запуска
log "Ожидание запуска контейнера..."
sleep 5

# Проверка статуса
if docker ps | grep -q "$CONTAINER_NAME"; then
    log "✅ Контейнер успешно запущен"
    
    # Показать логи
    info "Последние логи:"
    docker logs --tail 20 "$CONTAINER_NAME"
    
    # Проверка health check
    log "Ожидание health check..."
    sleep 10
    
    PORT=$(docker port "$CONTAINER_NAME" 8000 | cut -d':' -f2)
    if curl -f "http://localhost:$PORT/api/v1/health" > /dev/null 2>&1; then
        log "✅ Health check прошел успешно"
        info "API доступен на: http://localhost:$PORT"
        info "Swagger UI: http://localhost:$PORT/docs"
    else
        error "❌ Health check не прошел"
    fi
    
else
    error "❌ Контейнер не запустился"
fi

log "=== УПРАВЛЕНИЕ КОНТЕЙНЕРОМ ==="
echo "Команды для управления:"
echo "  Логи:      docker logs -f $CONTAINER_NAME"
echo "  Остановка: docker stop $CONTAINER_NAME"
echo "  Удаление:  docker rm $CONTAINER_NAME"
echo "  Консоль:   docker exec -it $CONTAINER_NAME /bin/bash"
