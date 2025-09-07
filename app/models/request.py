"""
Модели для входящих запросов
"""

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from enum import Enum
import re


class AnalysisMode(str, Enum):
    """Режимы анализа трендов"""
    TOPIC = "topic"  # официальная сущность Google
    TERM = "term"    # ключевая фраза для поиска
    AUTO = "auto"    # автоматическое определение


class SearchProperty(str, Enum):
    """Тип поиска в Google Trends"""
    WEB = ""          # веб-поиск (по умолчанию)
    IMAGES = "images"  # поиск по изображениям
    NEWS = "news"     # поиск новостей
    YOUTUBE = "youtube"  # поиск на YouTube
    FROOGLE = "froogle"  # Google Shopping


class AnalyzeRequest(BaseModel):
    """Запрос на анализ тренда персоны для FastAPI"""
    
    person_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Имя персоны для анализа трендов",
        example="Elon Musk"
    )
    
    timeframe: Optional[str] = Field(
        default="today 12-m",
        description="Временной диапазон",
        example="today 12-m"
    )
    
    geo: Optional[str] = Field(
        default="",
        max_length=10,
        description="Географический код (например: 'US', 'RU', '' для мира)",
        example="US"
    )
    
    @field_validator('person_name')
    @classmethod
    def validate_person_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Имя персоны не может быть пустым')
        
        v = v.strip()
        
        # Проверяем недопустимые символы
        forbidden_chars = ['<', '>', '"', "'", '&', '\n', '\r', '\t', '\\', '/', '|']
        for char in forbidden_chars:
            if char in v:
                raise ValueError(f'Имя персоны содержит недопустимый символ: {char}')
        
        # Проверяем, что имя содержит хотя бы одну букву
        if not re.search(r'[a-zA-Zа-яёА-ЯЁ]', v):
            raise ValueError('Имя персоны должно содержать хотя бы одну букву')
            
        return v
    
    @field_validator('geo')
    @classmethod
    def validate_geo(cls, v):
        if v is None:
            return ""
        
        v = v.strip().upper()
        
        # Пустая строка допустима (означает весь мир)
        if v == "":
            return v
            
        # Проверяем формат (2 буквы для стран)
        if not re.match(r'^[A-Z]{2}$', v):
            raise ValueError('Географический код должен состоять из 2 букв (например: US, RU) или быть пустым')
            
        return v
    
    @field_validator('timeframe')
    @classmethod
    def validate_timeframe(cls, v):
        if not v:
            return "today 12-m"
        
        valid_timeframes = [
            'now 1-H', 'now 4-H', 'now 1-d', 'now 7-d',
            'today 1-m', 'today 3-m', 'today 12-m', 'today 5-y',
            'all'
        ]
        
        if v not in valid_timeframes:
            # Проверяем кастомный диапазон (YYYY-MM-DD YYYY-MM-DD)
            if not re.match(r'^\d{4}-\d{2}-\d{2} \d{4}-\d{2}-\d{2}$', v):
                raise ValueError(f'Неверный формат временного диапазона. Используйте один из: {", ".join(valid_timeframes)} или YYYY-MM-DD YYYY-MM-DD')
        
        return v


class BatchAnalyzeRequest(BaseModel):
    """Запрос на пакетный анализ нескольких персон"""
    
    person_names: List[str] = Field(
        ...,
        min_items=1,
        max_items=10,
        description="Список имен персон для анализа (максимум 10)",
        example=["Elon Musk", "Jeff Bezos", "Bill Gates"]
    )
    
    timeframe: Optional[str] = Field(
        default="today 12-m",
        description="Временной диапазон для всех персон",
        example="today 12-m"
    )
    
    geo: Optional[str] = Field(
        default="",
        max_length=10,
        description="Географический код для всех персон",
        example="US"
    )
    
    @field_validator('person_names')
    @classmethod
    def validate_person_names(cls, v):
        if not v:
            raise ValueError('Список имен не может быть пустым')
        
        validated_names = []
        for name in v:
            if not name or not name.strip():
                raise ValueError('Имя персоны не может быть пустым')
            
            name = name.strip()
            
            # Проверяем недопустимые символы
            forbidden_chars = ['<', '>', '"', "'", '&', '\n', '\r', '\t', '\\', '/', '|']
            for char in forbidden_chars:
                if char in name:
                    raise ValueError(f'Имя персоны "{name}" содержит недопустимый символ: {char}')
            
            # Проверяем, что имя содержит хотя бы одну букву
            if not re.search(r'[a-zA-Zа-яёА-ЯЁ]', name):
                raise ValueError(f'Имя персоны "{name}" должно содержать хотя бы одну букву')
                
            validated_names.append(name)
            
        return validated_names
    
    @field_validator('geo')
    @classmethod
    def validate_geo(cls, v):
        if v is None:
            return ""
        
        v = v.strip().upper()
        
        # Пустая строка допустима (означает весь мир)
        if v == "":
            return v
            
        # Проверяем формат (2 буквы для стран)
        if not re.match(r'^[A-Z]{2}$', v):
            raise ValueError('Географический код должен состоять из 2 букв (например: US, RU) или быть пустым')
            
        return v
    
    @field_validator('timeframe')
    @classmethod
    def validate_timeframe(cls, v):
        if not v:
            return "today 12-m"
        
        valid_timeframes = [
            'now 1-H', 'now 4-H', 'now 1-d', 'now 7-d',
            'today 1-m', 'today 3-m', 'today 12-m', 'today 5-y',
            'all'
        ]
        
        if v not in valid_timeframes:
            # Проверяем кастомный диапазон (YYYY-MM-DD YYYY-MM-DD)
            if not re.match(r'^\d{4}-\d{2}-\d{2} \d{4}-\d{2}-\d{2}$', v):
                raise ValueError(f'Неверный формат временного диапазона. Используйте один из: {", ".join(valid_timeframes)} или YYYY-MM-DD YYYY-MM-DD')
        
        return v


class ChartRequest(BaseModel):
    """Запрос на создание графика"""
    
    person_name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Имя персоны для графика"
    )
    
    timeframe: str = Field(
        default="today 12-m",
        description="Временной диапазон"
    )
    
    geo: str = Field(
        default="",
        max_length=10,
        description="Географический код"
    )
    
    gprop: SearchProperty = Field(
        default=SearchProperty.WEB,
        description="Тип поиска"
    )
    
    width: int = Field(
        default=12,
        ge=6,
        le=20,
        description="Ширина графика в дюймах"
    )
    
    height: int = Field(
        default=6,
        ge=4,
        le=12,
        description="Высота графика в дюймах"
    )
    
    dpi: int = Field(
        default=100,
        ge=50,
        le=300,
        description="Разрешение графика (DPI)"
    )
    
    smooth: bool = Field(
        default=True,
        description="Применить сглаживание кривой"
    )


class HealthRequest(BaseModel):
    """Запрос проверки состояния сервиса"""
    
    include_details: bool = Field(
        default=False,
        description="Включить детальную информацию о состоянии"
    )
