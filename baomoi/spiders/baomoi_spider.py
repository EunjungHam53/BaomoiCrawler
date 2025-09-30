import scrapy
from datetime import datetime, timedelta
import json
from urllib.parse import urljoin


class BaomoiSpider(scrapy.Spider):
    name = 'baomoi'
    allowed_domains = ['baomoi.com']
    
    # Cấu hình custom - có thể truyền từ command line
    custom_settings = {
        'FEED_FORMAT': 'jsonlines',
        'FEED_URI': 'baomoi_%(time)s.jsonl',
        'FEED_EXPORT_ENCODING': 'utf-8',
        
        # Thiết lập delay để tránh bị chặn
        'DOWNLOAD_DELAY': 2,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        
        # Auto throttle
        'AUTOTHROTTLE_ENABLED': True,
        'AUTOTHROTTLE_START_DELAY': 1,
        'AUTOTHROTTLE_MAX_DELAY': 5,
        
        # User agent
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        
        # Concurrent requests
        'CONCURRENT_REQUESTS': 8,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 4,
    }
    
    def __init__(self, days=None, category=None, *args, **kwargs):
        super(BaomoiSpider, self).__init__(*args, **kwargs)
        
        # Số ngày muốn crawl (mặc định 7 ngày)
        self.days_back = int(days) if days else 7
        self.cutoff_date = datetime.now() - timedelta(days=self.days_back)
        
        # Danh mục cần crawl (nếu có)
        self.category = category
        
        # URL bắt đầu
        if category:
            self.start_urls = [f'https://baomoi.com/{category}.epi']
        else:
            self.start_urls = ['https://baomoi.com/']
        
        self.logger.info(f"Bắt đầu crawl từ ngày: {self.cutoff_date.strftime('%Y-%m-%d')}")
        if category:
            self.logger.info(f"Danh mục: {category}")
    
    def parse(self, response):
        """Parse trang chủ hoặc trang danh mục"""
        
        # Lấy tất cả các bài viết từ trang
        articles = response.css('article.story, div.story, div.bm-item')
        
        self.logger.info(f"Tìm thấy {len(articles)} bài viết trên trang {response.url}")
        
        for article in articles:
            # Lấy link bài viết
            article_url = article.css('a::attr(href)').get()
            
            if article_url:
                article_url = response.urljoin(article_url)
                
                # Crawl chi tiết bài viết
                yield scrapy.Request(
                    article_url,
                    callback=self.parse_article,
                    errback=self.error_handler,
                    dont_filter=False
                )
        
        # Tìm nút phân trang "Xem thêm" hoặc "Trang tiếp theo"
        # Baomoi thường dùng infinite scroll, nhưng cũng có thể có phân trang
        next_page = response.css('a.next-page::attr(href), a[rel="next"]::attr(href), button.load-more::attr(data-url)').get()
        
        if next_page:
            next_page_url = response.urljoin(next_page)
            self.logger.info(f"Chuyển sang trang tiếp theo: {next_page_url}")
            yield scrapy.Request(next_page_url, callback=self.parse)
    
    def parse_article(self, response):
        """Parse chi tiết bài viết"""
        
        try:
            # Lấy thời gian đăng
            time_str = response.css('time::attr(datetime)').get() or \
                      response.css('.time::text, .date::text, span[class*="time"]::text').get()
            
            # Parse thời gian
            article_date = None
            if time_str:
                try:
                    # Thử các format khác nhau
                    for fmt in ['%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S', '%d/%m/%Y %H:%M', '%d/%m/%Y']:
                        try:
                            article_date = datetime.strptime(time_str.strip(), fmt)
                            break
                        except:
                            continue
                except Exception as e:
                    self.logger.warning(f"Không parse được thời gian: {time_str}")
            
            # Kiểm tra xem bài viết có nằm trong khoảng thời gian cần crawl không
            if article_date and article_date < self.cutoff_date:
                self.logger.info(f"Bài viết quá cũ ({article_date}), bỏ qua")
                return
            
            # Lấy tiêu đề
            title = response.css('h1::text, h1.title::text, .article-title::text').get()
            if not title:
                title = response.css('h1 *::text').getall()
                title = ' '.join(title).strip() if title else None
            
            # Lấy mô tả/sapo
            description = response.css('.article-sapo::text, .sapo::text, .description::text, .lead::text').get()
            if not description:
                description = response.css('.article-sapo *::text, .sapo *::text').getall()
                description = ' '.join(description).strip() if description else None
            
            # Lấy nội dung chính
            # Thử nhiều selector khác nhau
            content_selectors = [
                '.article-body',
                '.article-content', 
                '.content-detail',
                'article .body',
                '.detail-content',
                '#article-body'
            ]
            
            content = None
            for selector in content_selectors:
                paragraphs = response.css(f'{selector} p::text, {selector} p *::text').getall()
                if paragraphs:
                    content = '\n\n'.join([p.strip() for p in paragraphs if p.strip()])
                    break
            
            # Nếu không tìm thấy nội dung, thử lấy toàn bộ text
            if not content:
                content = response.css('article ::text').getall()
                content = ' '.join([t.strip() for t in content if t.strip()])
            
            # Lấy tác giả (nếu có)
            author = response.css('.author::text, .author-name::text, [rel="author"]::text').get()
            
            # Lấy nguồn
            source = response.css('.source::text, .source-name::text, .publisher::text').get()
            
            # Lấy tags/từ khóa
            tags = response.css('.tags a::text, .keywords a::text, .tag-item::text').getall()
            
            # Tạo item
            item = {
                'url': response.url,
                'title': title.strip() if title else None,
                'description': description.strip() if description else None,
                'content': content.strip() if content else None,
                'author': author.strip() if author else None,
                'source': source.strip() if source else None,
                'published_date': article_date.isoformat() if article_date else time_str,
                'tags': [tag.strip() for tag in tags if tag.strip()] if tags else [],
                'crawled_at': datetime.now().isoformat()
            }
            
            # Chỉ yield nếu có tiêu đề hoặc nội dung
            if item['title'] or item['content']:
                yield item
            else:
                self.logger.warning(f"Bài viết không có tiêu đề hoặc nội dung: {response.url}")
                
        except Exception as e:
            self.logger.error(f"Lỗi khi parse bài viết {response.url}: {str(e)}")
    
    def error_handler(self, failure):
        """Xử lý lỗi khi request"""
        self.logger.error(f"Request failed: {failure.request.url}")
        self.logger.error(f"Error: {repr(failure)}")