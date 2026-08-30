import json
import scrapy
from scrapy.crawler import CrawlerProcess

class JsonWriterPipeline:
    def open_spider(self, spider):
        self.quotes = []
        self.authors_dict = {}

    def process_item(self, item, spider):
        item_type = item.get('type')
        
        if item_type == 'quote':
            self.quotes.append({
                "tags": item.get('tags'),
                "author": item.get('author'),
                "quote": item.get('quote')
            })
            
        elif item_type == 'author':
            fullname = item.get('fullname')
            if fullname not in self.authors_dict:
                self.authors_dict[fullname] = {
                    "fullname": fullname,
                    "born_date": item.get('born_date'),
                    "born_location": item.get('born_location'),
                    "description": item.get('description')
                }
        return item

    def close_spider(self, spider):
        with open('qoutes.json', 'w', encoding='utf-8') as f:
            json.dump(self.quotes, f, ensure_ascii=False, indent=2)
            
        with open('authors.json', 'w', encoding='utf-8') as f:
            json.dump(list(self.authors_dict.values()), f, ensure_ascii=False, indent=2)

class QuotesSpider(scrapy.Spider):
    name = "quotes_spider"
    start_urls = ['http://quotes.toscrape.com']
    
    custom_settings = {
        'ITEM_PIPELINES': {'__main__.JsonWriterPipeline': 1},
        'LOG_LEVEL': 'INFO'
    }

    def parse(self, response):
        for quote_block in response.css('div.quote'):
            tags = quote_block.css('div.tags a.tag::text').getall()
            author = quote_block.css('small.author::text').get()
            quote_text = quote_block.css('span.text::text').get()

            yield {
                'type': 'quote',
                'tags': tags,
                'author': author,
                'quote': quote_text
            }

            author_link = quote_block.css('span a::attr(href)').get()
            if author_link:
                yield response.follow(author_link, self.parse_author)

        next_page = response.css('li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)

    def parse_author(self, response):
        fullname = response.css('h3.author-title::text').get().strip()
        born_date = response.css('span.author-born-date::text').get().strip()
        born_location = response.css('span.author-born-location::text').get().strip()
        description = response.css('div.author-description::text').get().strip()

        yield {
            'type': 'author',
            'fullname': fullname,
            'born_date': born_date,
            'born_location': born_location,
            'description': description
        }

if __name__ == '__main__':
    print("Починаємо скрапінг сайту http://quotes.toscrape.com...")
    process = CrawlerProcess()
    process.crawl(QuotesSpider)
    process.start()
    print("Скрапінг завершено! Файли qoutes.json та authors.json успішно створено.")