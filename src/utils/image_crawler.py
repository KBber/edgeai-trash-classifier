import os
import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import urljoin

class ImageCrawler:
    def __init__(self, base_url, output_dir='dataset', categories=None):
        self.base_url = base_url
        self.output_dir = output_dir
        self.categories = categories or []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        for category in self.categories:
            os.makedirs(os.path.join(self.output_dir, category), exist_ok=True)
    
    def get_page_content(self, url):
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def parse_images(self, html, category=None):
        soup = BeautifulSoup(html, 'html.parser')
        img_tags = soup.find_all('img')
        
        images = []
        for img in img_tags:
            src = img.get('src') or img.get('data-src')
            if src and not src.startswith('data:image'):
                img_url = urljoin(self.base_url, src)
                images.append(img_url)
        
        return images
    
    def download_image(self, url, category=None):
        try:
            filename = os.path.basename(url).split('?')[0]
            if not filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                filename += '.jpg'
                
            save_path = os.path.join(self.output_dir, category, filename) if category else os.path.join(self.output_dir, filename)
            
            if os.path.exists(save_path):
                return False
                
            response = requests.get(url, headers=self.headers, stream=True, timeout=10)
            response.raise_for_status()
            
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
            
            print(f"Downloaded: {url}")
            return True
            
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            return False
    
    def crawl(self, max_pages=5, delay=1):
        for category in self.categories:
            category_url = urljoin(self.base_url, category)
            
            for page in range(1, max_pages + 1):
                page_url = f"{category_url}?page={page}" if page > 1 else category_url
                print(f"Crawling {page_url}")
                
                html = self.get_page_content(page_url)
                if not html:
                    continue
                    
                image_urls = self.parse_images(html, category)
                for img_url in image_urls:
                    self.download_image(img_url, category)
                    time.sleep(random.uniform(delay * 0.5, delay * 1.5))
                
                time.sleep(delay)

if __name__ == '__main__':
    # 示例用法
    categories = ['plastic', 'paper', 'metal', 'glass', 'organic']
    crawler = ImageCrawler(
        base_url='https:',
        output_dir='dataset',
        categories=categories
    )
    crawler.crawl(max_pages=3, delay=2)