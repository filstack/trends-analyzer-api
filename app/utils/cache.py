"""
Простой in-memory кэш для данных приложения
"""

import time
import hashlib
import logging
from typing import Any, Optional, Dict
from dataclasses import dataclass
from threading import Lock

logger = logging.getLogger(__name__)


@dataclass
class CacheEntry:
    """Запись в кэше"""
    value: Any
    timestamp: float
    ttl: int  # время жизни в секундах
    
    def is_expired(self) -> bool:
        """Проверка, истек ли срок действия записи"""
        return time.time() - self.timestamp > self.ttl


class SimpleCache:
    """Простой thread-safe in-memory кэш"""
    
    def __init__(self):
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = Lock()
        
    def _generate_key(self, *args, **kwargs) -> str:
        """Генерация ключа кэша из аргументов"""
        key_string = str(args) + str(sorted(kwargs.items()))
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """Получение значения из кэша"""
        with self._lock:
            entry = self._cache.get(key)
            
            if entry is None:
                return None
                
            if entry.is_expired():
                del self._cache[key]
                logger.debug(f"Cache entry expired and removed: {key}")
                return None
                
            logger.debug(f"Cache hit: {key}")
            return entry.value
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Сохранение значения в кэш"""
        with self._lock:
            entry = CacheEntry(
                value=value,
                timestamp=time.time(),
                ttl=ttl
            )
            self._cache[key] = entry
            logger.debug(f"Cache set: {key} (TTL: {ttl}s)")
    
    def delete(self, key: str) -> None:
        """Удаление значения из кэша"""
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                logger.debug(f"Cache deleted: {key}")
    
    def clear(self) -> None:
        """Очистка всего кэша"""
        with self._lock:
            count = len(self._cache)
            self._cache.clear()
            logger.info(f"Cache cleared: {count} entries removed")
    
    def cleanup_expired(self) -> int:
        """Удаление истекших записей"""
        with self._lock:
            expired_keys = []
            for key, entry in self._cache.items():
                if entry.is_expired():
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self._cache[key]
            
            if expired_keys:
                logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")
            
            return len(expired_keys)
    
    def get_stats(self) -> Dict[str, Any]:
        """Получение статистики кэша"""
        with self._lock:
            total_entries = len(self._cache)
            expired_count = sum(1 for entry in self._cache.values() if entry.is_expired())
            
            return {
                "total_entries": total_entries,
                "active_entries": total_entries - expired_count,
                "expired_entries": expired_count,
                "memory_usage_kb": len(str(self._cache)) // 1024
            }
    
    def cached_method(self, ttl: int = 3600):
        """Декоратор для кэширования результатов методов"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                # Создаем ключ из имени функции и аргументов
                key = f"{func.__name__}:{self._generate_key(*args, **kwargs)}"
                
                # Пытаемся получить из кэша
                cached_result = self.get(key)
                if cached_result is not None:
                    return cached_result
                
                # Выполняем функцию и кэшируем результат
                result = func(*args, **kwargs)
                if result is not None:  # Не кэшируем None результаты
                    self.set(key, result, ttl)
                
                return result
            return wrapper
        return decorator


# Глобальный экземпляр кэша
global_cache = SimpleCache()


def cache_trends_data(ttl: int = 3600):
    """Декоратор для кэширования данных трендов"""
    def decorator(func):
        def wrapper(self, person_name: str, geo: str = "", timeframe: str = "today 12-m", **kwargs):
            # Создаем уникальный ключ для комбинации параметров
            cache_key = f"trends:{global_cache._generate_key(person_name, geo, timeframe)}"
            
            # Проверяем кэш
            cached_result = global_cache.get(cache_key)
            if cached_result is not None:
                logger.info(f"Cache hit for trends data: {person_name}")
                return cached_result
            
            # Выполняем функцию
            result = func(self, person_name, geo, timeframe, **kwargs)
            
            # Кэшируем только успешные результаты
            if result and hasattr(result, 'status') and result.status == 'ok':
                global_cache.set(cache_key, result, ttl)
                logger.info(f"Cached trends data: {person_name}")
            
            return result
        return wrapper
    return decorator
