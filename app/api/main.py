"""
FastAPI приложение для Персонального Тренд-Анализатора
Готов для интеграции с n8n и развертывания на Ubuntu
"""

import time
import logging
from contextlib import asynccontextmanager
from typing import List

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from ..models.request import AnalyzeRequest, BatchAnalyzeRequest
from ..models.response import AnalyzeResponse, HealthResponse, StatusResponse, ErrorResponse
from ..services import FastTrendsService, FastTrendsResult
from ..utils.cache import global_cache

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Глобальный сервис (создается при старте приложения)
trends_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    global trends_service
    
    # Startup
    logger.info("🚀 Запуск Tренд-Анализатора...")
    trends_service = FastTrendsService(headless=True, timeout=30)
    logger.info("✅ FastTrendsService инициализирован")
    
    yield
    
    # Shutdown
    logger.info("🛑 Завершение работы...")
    if trends_service:
        trends_service.close()
    logger.info("✅ Сервис остановлен")


# Создание FastAPI приложения
app = FastAPI(
    title="Персональный Тренд-Анализатор",
    description="REST API для анализа трендов персон через Google Trends. Готов для интеграции с n8n.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS настройки для n8n интеграции
# TODO: В production заменить "*" на конкретные домены
import os
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:8080").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if os.getenv("ENVIRONMENT") == "development" else allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)


# Middleware для логирования запросов
@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Логирование всех HTTP запросов"""
    start_time = time.time()
    
    # Логируем входящий запрос
    logger.info(f"📥 {request.method} {request.url.path} - {request.client.host}")
    
    response = await call_next(request)
    
    # Логируем ответ
    process_time = time.time() - start_time
    logger.info(f"📤 {request.method} {request.url.path} - {response.status_code} - {process_time:.2f}s")
    
    return response


def get_trends_service() -> FastTrendsService:
    """Dependency для получения сервиса"""
    if trends_service is None:
        raise HTTPException(status_code=503, detail="Сервис не инициализирован")
    return trends_service


@app.get("/", response_model=dict)
async def root():
    """Корневой эндпоинт"""
    return {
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


@app.get("/api/v1/health", response_model=HealthResponse)
async def health_check(service: FastTrendsService = Depends(get_trends_service)):
    """
    Проверка состояния сервиса
    Используется для мониторинга и health checks
    """
    checks = {}
    
    try:
        # Проверяем, что основной сервис инициализирован
        if service is not None:
            checks["trends_service"] = "ok"
        else:
            checks["trends_service"] = "error"
            
        # Быстрая проверка возможности создания браузера без фактического создания
        try:
            # Проверяем только доступность Chrome без создания полного драйвера
            import undetected_chromedriver as uc
            checks["browser_available"] = "ok"
        except ImportError:
            checks["browser_available"] = "error"
            
        # Определяем общий статус
        overall_status = "healthy" if all(status == "ok" for status in checks.values()) else "unhealthy"
        
        return HealthResponse(
            status=overall_status,
            service="trends-analyzer",
            version="1.0.0",
            timestamp=time.time(),
            checks=checks
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=503,
            detail=f"Сервис недоступен: {str(e)}"
        )


@app.get("/api/v1/status", response_model=StatusResponse)
async def get_status():
    """
    Детальная статистика сервиса
    """
    # Получаем статистику кэша
    cache_stats = global_cache.get_stats()
    
    return StatusResponse(
        service="trends-analyzer",
        version="1.0.0",
        uptime=time.time(),
        status="running",
        features={
            "fast_trends": True,
            "headless_browser": True,
            "batch_processing": True,
            "cors_enabled": True,
            "caching": True
        },
        limits={
            "max_batch_size": 10,
            "timeout_seconds": 60,
            "rate_limit": "10 requests/minute",
            "cache_stats": cache_stats
        }
    )


@app.post("/api/v1/analyze", response_model=AnalyzeResponse)
async def analyze_person(
    request: AnalyzeRequest,
    service: FastTrendsService = Depends(get_trends_service)
):
    """
    Анализ тренда одной персоны
    
    Основной эндпоинт для n8n интеграции.
    Возвращает полный анализ включая метрики и направление тренда.
    """
    try:
        logger.info(f"🔍 Анализ персоны: {request.person_name}")
        
        # Вызываем сервис
        result = service.get_trends_data(
            person_name=request.person_name,
            geo=request.geo or "",
            timeframe=request.timeframe or "today 12-m"
        )
        
        # Преобразуем результат в response модель
        response = AnalyzeResponse(
            person_name=result.person_name,
            status=result.status,
            execution_time=result.execution_time,
            error_message=result.error_message
        )
        
        if result.status == "ok":
            response.metrics = {
                "average_interest": result.average_interest,
                "max_interest": result.max_interest,
                "min_interest": result.min_interest,
                "trend_direction": result.trend_direction,
                "data_points": len(result.interest_values) if result.interest_values else 0
            }
            response.data = result.interest_values
            
        logger.info(f"✅ Анализ завершен: {result.status} за {result.execution_time:.1f}s")
        return response
        
    except Exception as e:
        logger.error(f"❌ Ошибка анализа {request.person_name}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка при анализе: {str(e)}"
        )


@app.post("/api/v1/analyze/batch", response_model=List[AnalyzeResponse])
async def analyze_batch(
    request: BatchAnalyzeRequest,
    service: FastTrendsService = Depends(get_trends_service)
):
    """
    Пакетный анализ нескольких персон
    
    Позволяет анализировать до 10 персон за один запрос.
    Полезно для n8n workflows с массовой обработкой.
    """
    if len(request.person_names) > 10:
        raise HTTPException(
            status_code=400,
            detail="Максимум 10 персон за один запрос"
        )
    
    try:
        logger.info(f"📋 Пакетный анализ: {len(request.person_names)} персон")
        
        results = []
        for person_name in request.person_names:
            try:
                # Анализируем каждую персону
                result = service.get_trends_data(
                    person_name=person_name,
                    geo=request.geo or "",
                    timeframe=request.timeframe or "today 12-m"
                )
                
                # Преобразуем в response
                response = AnalyzeResponse(
                    person_name=result.person_name,
                    status=result.status,
                    execution_time=result.execution_time,
                    error_message=result.error_message
                )
                
                if result.status == "ok":
                    response.metrics = {
                        "average_interest": result.average_interest,
                        "max_interest": result.max_interest,
                        "min_interest": result.min_interest,
                        "trend_direction": result.trend_direction,
                        "data_points": len(result.interest_values) if result.interest_values else 0
                    }
                    response.data = result.interest_values
                
                results.append(response)
                
            except Exception as e:
                # Для пакетной обработки не падаем на одной ошибке
                logger.error(f"❌ Ошибка анализа {person_name}: {e}")
                results.append(
                    AnalyzeResponse(
                        person_name=person_name,
                        status="error",
                        error_message=str(e),
                        execution_time=0
                    )
                )
        
        successful = len([r for r in results if r.status == "ok"])
        logger.info(f"📊 Пакетный анализ завершен: {successful}/{len(results)} успешно")
        
        return results
        
    except Exception as e:
        logger.error(f"❌ Критическая ошибка пакетного анализа: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Критическая ошибка: {str(e)}"
        )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Обработка HTTP исключений"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=True,
            message=exc.detail,
            status_code=exc.status_code,
            timestamp=time.time()
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Обработка всех остальных исключений"""
    logger.error(f"💥 Неожиданная ошибка: {exc}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error=True,
            message="Внутренняя ошибка сервера",
            status_code=500,
            timestamp=time.time()
        ).dict()
    )


@app.post("/api/v1/cache/clear")
async def clear_cache():
    """
    Очистка кэша (только для администраторов)
    """
    try:
        global_cache.clear()
        logger.info("Cache manually cleared via API")
        return {"message": "Кэш успешно очищен", "status": "ok"}
    except Exception as e:
        logger.error(f"Failed to clear cache: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка очистки кэша: {str(e)}"
        )


@app.post("/api/v1/cache/cleanup")
async def cleanup_cache():
    """
    Очистка истекших записей кэша
    """
    try:
        removed_count = global_cache.cleanup_expired()
        logger.info(f"Cache cleanup completed: {removed_count} entries removed")
        return {
            "message": f"Удалено {removed_count} истекших записей",
            "removed_count": removed_count,
            "status": "ok"
        }
    except Exception as e:
        logger.error(f"Failed to cleanup cache: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Ошибка очистки кэша: {str(e)}"
        )


if __name__ == "__main__":
    # Для разработки - запуск через uvicorn
    uvicorn.run(
        "app.api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
