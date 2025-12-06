import json
from functools import wraps
from typing import Any, Optional
import time

# Простое in-memory кэширование (без Redis)
class MemoryCache:
    def __init__(self):
        self._cache = {}
        self.available = True

    def get(self, key: str) -> Optional[Any]:
        """Получить данные из кэша"""
        if key in self._cache:
            data, expiry = self._cache[key]
            if time.time() < expiry:
                return data
            else:
                del self._cache[key]
        return None

    def set(self, key: str, value: Any, expire: int = 300) -> bool:
        """Сохранить данные в кэш"""
        try:
            expiry = time.time() + expire
            self._cache[key] = (value, expiry)
            return True
        except Exception:
            return False

    def delete(self, key: str) -> bool:
        """Удалить данные из кэша"""
        if key in self._cache:
            del self._cache[key]
            return True
        return False

    def delete_pattern(self, pattern: str) -> bool:
        """Удалить данные по паттерну"""
        keys_to_delete = [key for key in self._cache.keys() if pattern in key]
        for key in keys_to_delete:
            del self._cache[key]
        return True

# Глобальный экземпляр кэша
cache = MemoryCache()

def cached(expire: int = 300, key_prefix: str = ""):
    """Декоратор для кэширования результатов функций"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = f"{key_prefix or func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Пробуем получить из кэша
            cached_result = cache.get(cache_key)
            if cached_result is not None:
                return cached_result
            
            # Выполняем функцию и сохраняем результат
            result = func(*args, **kwargs)
            cache.set(cache_key, result, expire)
            
            return result
        return wrapper
    return decorator

def invalidate_cache(pattern: str):
    """Декоратор для инвалидации кэша"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            cache.delete_pattern(pattern)
            return result
        return wrapper
    return decorator