"""
Модели данных для FastAPI приложения
"""

# Импорт моделей запросов
from .request import (
    AnalyzeRequest,
    BatchAnalyzeRequest
)

# Импорт моделей ответов  
from .response import (
    AnalyzeResponse,
    HealthResponse,
    StatusResponse,
    ErrorResponse
)

__all__ = [
    # Модели запросов
    "AnalyzeRequest",
    "BatchAnalyzeRequest",
    
    # Модели ответов
    "AnalyzeResponse", 
    "HealthResponse",
    "StatusResponse",
    "ErrorResponse"
]