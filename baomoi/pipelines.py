from scrapy.exceptions import DropItem
import re
import hashlib


class TextCleanerPipeline:
    """
    Pipeline để làm sạch text:
    - Loại bỏ khoảng trắng thừa
    - Loại bỏ ký tự đặc biệt không mong muốn
    - Chuẩn hóa text
    """
    
    def process_item(self, item, spider):
        # Làm sạch title
        if item.get('title'):
            item['title'] = self.clean_text(item['title'])
        
        # Làm sạch description
        if item.get('description'):
            item['description'] = self.clean_text(item['description'])
        
        # Làm sạch content
        if item.get('content'):
            item['content'] = self.clean_text(item['content'])
        
        # Làm sạch author
        if item.get('author'):
            item['author'] = self.clean_text(item['author'])
        
        # Làm sạch source
        if item.get('source'):
            item['source'] = self.clean_text(item['source'])
        
        return item
    
    @staticmethod
    def clean_text(text):
        """Làm sạch text"""
        if not text:
            return text
        
        # Loại bỏ khoảng trắng thừa
        text = re.sub(r'\s+', ' ', text)
        
        # Loại bỏ khoảng trắng đầu cuối
        text = text.strip()
        
        return text


class DuplicatesPipeline:
    """
    Pipeline để loại bỏ các bài viết trùng lặp dựa trên URL
    """
    
    def __init__(self):
        self.urls_seen = set()
        self.content_hashes = set()
    
    def process_item(self, item, spider):
        # Kiểm tra URL trùng lặp
        url = item.get('url')
        if url in self.urls_seen:
            raise DropItem(f"Bài viết trùng lặp (URL): {url}")
        
        self.urls_seen.add(url)
        
        # Kiểm tra nội dung trùng lặp (dựa trên hash của title + content)
        if item.get('title') and item.get('content'):
            content_str = f"{item['title']}_{item['content'][:500]}"  # Chỉ lấy 500 ký tự đầu
            content_hash = hashlib.md5(content_str.encode('utf-8')).hexdigest()
            
            if content_hash in self.content_hashes:
                raise DropItem(f"Bài viết trùng lặp (nội dung): {url}")
            
            self.content_hashes.add(content_hash)
        
        return item