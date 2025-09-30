# Scrapy settings for baomoi project

BOT_NAME = 'baomoi'

SPIDER_MODULES = ['baomoi.spiders']
NEWSPIDER_MODULE = 'baomoi.spiders'

# Tuân thủ robots.txt (khuyến nghị: True để tôn trọng quy tắc của website)
ROBOTSTXT_OBEY = True

# Cấu hình User-Agent
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Concurrent requests
CONCURRENT_REQUESTS = 8
CONCURRENT_REQUESTS_PER_DOMAIN = 4

# Download delay (giây) - thời gian chờ giữa các request
DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = True

# Cookies
COOKIES_ENABLED = True

# Telnet Console
TELNETCONSOLE_ENABLED = False

# Override default request headers
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8',
    'Accept-Language': 'vi-VN,vi;q=0.9,en-US;q=0.8,en;q=0.7',
    'Accept-Encoding': 'gzip, deflate, br',
}

# Configure item pipelines
ITEM_PIPELINES = {
    'baomoi.pipelines.TextCleanerPipeline': 300,
    'baomoi.pipelines.DuplicatesPipeline': 400,
}

# Enable and configure the AutoThrottle extension
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 1
AUTOTHROTTLE_MAX_DELAY = 5
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0
AUTOTHROTTLE_DEBUG = False

# Enable and configure HTTP caching
HTTPCACHE_ENABLED = True
HTTPCACHE_EXPIRATION_SECS = 86400  # 24 giờ
HTTPCACHE_DIR = 'httpcache'
HTTPCACHE_IGNORE_HTTP_CODES = [500, 502, 503, 504, 408, 429]
HTTPCACHE_STORAGE = 'scrapy.extensions.httpcache.FilesystemCacheStorage'

# Retry settings
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]

# Timeout
DOWNLOAD_TIMEOUT = 30

# Redirect
REDIRECT_ENABLED = True
REDIRECT_MAX_TIMES = 5

# Log settings
LOG_LEVEL = 'INFO'
LOG_FILE = 'scrapy.log'
LOG_ENCODING = 'utf-8'

# Feed settings - xuất dữ liệu
FEEDS = {
    'baomoi_%(time)s.jsonl': {
        'format': 'jsonlines',
        'encoding': 'utf-8',
        'store_empty': False,
        'fields': ['url', 'title', 'description', 'content', 'author', 'source', 'published_date', 'tags', 'crawled_at'],
        'indent': None,
    },
}

# Depth limit
DEPTH_LIMIT = 3
DEPTH_PRIORITY = 1

# Request fingerprinter
REQUEST_FINGERPRINTER_IMPLEMENTATION = '2.7'

# Twisted reactor
TWISTED_REACTOR = 'twisted.internet.asyncioreactor.AsyncioSelectorReactor'