"""
Конфигурация приложения
"""

from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Настройки приложения"""
    
    # Google Trends настройки
    default_timeout: int = 5
    default_retries: int = 3
    default_sleep_sec: float = 1.0
    
    # Параметры по умолчанию для анализа
    default_timeframe: str = "today 12-m"  # последние 12 месяцев
    default_geo: str = ""  # весь мир
    default_gprop: str = ""  # веб-поиск
    
    # Настройки API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Настройки кэширования
    cache_enabled: bool = True
    cache_ttl: int = 3600  # время жизни кэша в секундах
    
    # Настройки графиков
    chart_width: int = 12
    chart_height: int = 6
    chart_dpi: int = 100
    
    class Config:
        env_file = ".env"


settings = Settings()
