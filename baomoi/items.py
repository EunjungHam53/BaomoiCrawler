import scrapy


class BaomoiItem(scrapy.Item):
    """
    Item để lưu trữ thông tin bài viết từ baomoi.com
    """
    # URL bài viết
    url = scrapy.Field()
    
    # Tiêu đề bài viết
    title = scrapy.Field()
    
    # Mô tả/sapo
    description = scrapy.Field()
    
    # Nội dung chính
    content = scrapy.Field()
    
    # Tác giả
    author = scrapy.Field()
    
    # Nguồn bài viết
    source = scrapy.Field()
    
    # Thời gian đăng
    published_date = scrapy.Field()
    
    # Tags/từ khóa
    tags = scrapy.Field()
    
    # Thời gian crawl
    crawled_at = scrapy.Field()