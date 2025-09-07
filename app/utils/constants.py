"""
Константы и настройки приложения
"""

# Временные диапазоны Google Trends
TIMEFRAME_MAP = {
    "today 1-m": "today 1-m",
    "today 3-m": "today 3-m", 
    "today 12-m": "today 12-m",
    "today 5-y": "today 5-y",
    "now 1-d": "now 1-d",
    "now 7-d": "now 7-d",
    "now 1-H": "now 1-H",
    "now 4-H": "now 4-H",
    "all": "all"
}

# Валидные временные диапазоны
VALID_TIMEFRAMES = list(TIMEFRAME_MAP.keys())

# Фразы, указывающие на отсутствие данных в Google Trends
NO_DATA_PHRASES = [
    "Not enough data", 
    "Недостаточно данных для вашего поискового запроса",
    "No data", 
    "Нет данных",
    "Sorry, there is not enough search volume",
    "К сожалению, недостаточный объем поисковых запросов"
]

# Недопустимые символы в именах персон
FORBIDDEN_CHARS = ['<', '>', '"', "'", '&', '\n', '\r', '\t', '\\', '/', '|']

# Селекторы для поиска данных графиков
CHART_SELECTORS = [
    '[data-ved] path[fill]',  # SVG элементы графика
    '.trends-chart-container',
    '[role="img"]',
    'g[fill] rect',  # Столбчатые диаграммы
]

# Регулярные выражения для поиска данных
DATA_PATTERNS = [
    r'"timeline":{"data":\[([\d,\[\]":-]+)\]',
    r'"default":{"timelineData":\[([\d,\[\]":-]+)\]',
    r'data:\[([\d,\s]+)\]',
]

# Настройки браузера Chrome
CHROME_OPTIONS = [
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--disable-gpu',
    '--disable-extensions',
    '--disable-web-security',
    '--allow-running-insecure-content',
    '--ignore-certificate-errors'
]

# Лимиты API
API_LIMITS = {
    "max_batch_size": 10,
    "max_retries": 3,
    "default_timeout": 30,
    "max_timeout": 120,
    "retry_delay_base": 2,  # секунды для экспоненциальной задержки
    "health_check_timeout": 10
}

# Настройки кэша (время жизни в секундах)
CACHE_TTL = {
    "trends_data": 3600,      # 1 час для данных трендов
    "health_check": 300,      # 5 минут для health check
    "browser_check": 600      # 10 минут для проверки браузера
}

# HTTP статус коды
HTTP_STATUS_CODES = {
    "validation_error": 400,
    "not_found": 404,
    "rate_limit": 429,
    "internal_error": 500,
    "service_unavailable": 503,
    "timeout": 408
}

# Сообщения по умолчанию
DEFAULT_MESSAGES = {
    "no_data": "Недостаточно данных для запроса",
    "browser_error": "Не удалось создать браузер",
    "parsing_error": "Не удалось извлечь данные трендов",
    "service_unavailable": "Сервис временно недоступен"
}
