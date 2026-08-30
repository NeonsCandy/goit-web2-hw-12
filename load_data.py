import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hw10.settings')
django.setup()

from quotes.models import Author, Quote, Tag

def load_data():
    with open('authors.json', 'r', encoding='utf-8') as f:
        authors = json.load(f)
        for a in authors:
            Author.objects.get_or_create(
                fullname=a['fullname'],
                defaults={
                    'born_date': a['born_date'],
                    'born_location': a['born_location'],
                    'description': a['description']
                }
            )
            
    with open('qoutes.json', 'r', encoding='utf-8') as f:
        quotes = json.load(f)
        for q in quotes:
            author = Author.objects.filter(fullname=q['author']).first()
            if author:
                quote_obj, created = Quote.objects.get_or_create(
                    quote=q['quote'],
                    author=author
                )
                for tag_name in q['tags']:
                    tag_obj, _ = Tag.objects.get_or_create(name=tag_name)
                    quote_obj.tags.add(tag_obj)
                    
    print("Дані успішно імпортовано в PostgreSQL!")

if __name__ == '__main__':
    load_data()