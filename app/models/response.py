"""
Модели для ответов FastAPI
Упрощенные модели для быстрой интеграции с n8n
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class AnalyzeResponse(BaseModel):
    """Ответ анализа тренда персоны"""
    
    person_name: str = Field(
        description="Имя анализируемой персоны",
        example="Elon Musk"
    )
    
    status: str = Field(
        description="Статус анализа: ok, no_data, error",
        example="ok"
    )
    
    execution_time: Optional[float] = Field(
        default=None,
        description="Время выполнения в секундах",
        example=45.2
    )
    
    metrics: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Метрики анализа (если статус ok)",
        example={
            "average_interest": 65.4,
            "max_interest": 92,
            "min_interest": 34,
            "trend_direction": "rising",
            "data_points": 12
        }
    )
    
    data: Optional[List[int]] = Field(
        default=None,
        description="Массив значений трендов (если статус ok)",
        example=[45, 52, 67, 78, 85, 92, 88, 76, 65, 58, 62, 71]
    )
    
    error_message: Optional[str] = Field(
        default=None,
        description="Сообщение об ошибке (если статус error)",
        example=None
    )


class HealthResponse(BaseModel):
    """Ответ проверки состояния сервиса"""
    
    status: str = Field(
        description="Состояние сервиса: healthy, unhealthy",
        example="healthy"
    )
    
    service: str = Field(
        description="Название сервиса",
        example="trends-analyzer"
    )
    
    version: str = Field(
        description="Версия API",
        example="1.0.0"
    )
    
    timestamp: float = Field(
        description="Время проверки (Unix timestamp)",
        example=1647875400.0
    )
    
    checks: Optional[Dict[str, str]] = Field(
        default=None,
        description="Результаты проверок компонентов",
        example={
            "trends_service": "ok",
            "browser_creation": "ok"
        }
    )


class StatusResponse(BaseModel):
    """Детальная статистика сервиса"""
    
    service: str = Field(
        description="Название сервиса",
        example="trends-analyzer"
    )
    
    version: str = Field(
        description="Версия",
        example="1.0.0"
    )
    
    uptime: float = Field(
        description="Время работы в секундах",
        example=3600.0
    )
    
    status: str = Field(
        description="Статус работы",
        example="running"
    )
    
    features: Optional[Dict[str, bool]] = Field(
        default=None,
        description="Доступные возможности",
        example={
            "fast_trends": True,
            "headless_browser": True,
            "batch_processing": True
        }
    )
    
    limits: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Ограничения сервиса",
        example={
            "max_batch_size": 10,
            "timeout_seconds": 60
        }
    )


class ErrorResponse(BaseModel):
    """Ответ при ошибке"""
    
    error: bool = Field(
        default=True,
        description="Флаг ошибки"
    )
    
    message: str = Field(
        description="Сообщение об ошибке",
        example="Внутренняя ошибка сервера"
    )
    
    status_code: int = Field(
        description="HTTP статус код",
        example=500
    )
    
    timestamp: float = Field(
        description="Время ошибки (Unix timestamp)",
        example=1647875400.0
    )