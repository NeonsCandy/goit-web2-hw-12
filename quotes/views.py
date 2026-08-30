from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Count
from django.contrib.auth.decorators import login_required
from .models import Quote, Author, Tag
from .forms import AuthorForm, QuoteForm 
import requests
from bs4 import BeautifulSoup
from django.contrib import messages
def index(request):
    quotes_list = Quote.objects.all().order_by('-id')
    
    paginator = Paginator(quotes_list, 10)
    page_number = request.GET.get('page')
    quotes = paginator.get_page(page_number)

    top_tags = Tag.objects.annotate(num_quotes=Count('quotes')).order_by('-num_quotes')[:10]

    return render(request, 'quotes/index.html', {'quotes': quotes, 'top_tags': top_tags})

def tag_detail(request, tag_name):
    tag = get_object_or_404(Tag, name=tag_name)
    quotes = tag.quotes.all()
    return render(request, 'quotes/tag_detail.html', {'tag': tag, 'quotes': quotes})

@login_required
def add_author(request):
    if request.method == 'POST':
        form = AuthorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = AuthorForm()
    return render(request, 'quotes/add_author.html', {'form': form})

def author_detail(request, author_id):
    author = get_object_or_404(Author, pk=author_id)
    return render(request, 'quotes/author_detail.html', {'author': author})

@login_required
def add_quote(request):
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('index')
    else:
        form = QuoteForm()
    return render(request, 'quotes/add_quote.html', {'form': form})

@login_required
def scrape_quotes(request):
    if request.method == 'POST':
        base_url = "http://quotes.toscrape.com"
        url = "/page/1/"
        
        pages_to_scrape = 2 
        
        while url and pages_to_scrape > 0:
            response = requests.get(base_url + url)
            soup = BeautifulSoup(response.text, 'html.parser')
            quotes = soup.find_all('div', class_='quote')

            for q in quotes:
                quote_text = q.find('span', class_='text').text
                author_name = q.find('small', class_='author').text
                tags = [tag.text for tag in q.find_all('a', class_='tag')]
                author_url = q.find('a', string='(about)')['href']
                
                author_obj = Author.objects.filter(fullname=author_name).first()
                
                if not author_obj:
                    a_res = requests.get(base_url + author_url)
                    a_soup = BeautifulSoup(a_res.text, 'html.parser')
                    born_date = a_soup.find('span', class_='author-born-date').text
                    born_location = a_soup.find('span', class_='author-born-location').text
                    description = a_soup.find('div', class_='author-description').text.strip()
                    
          
                    author_obj = Author.objects.create(
                        fullname=author_name,
                        born_date=born_date,
                        born_location=born_location,
                        description=description
                    )
                
        
                quote_obj, created = Quote.objects.get_or_create(
                    quote=quote_text,
                    author=author_obj
                )
                
                if created:
                    for tag_name in tags:
                        tag_obj, _ = Tag.objects.get_or_create(name=tag_name)
                        quote_obj.tags.add(tag_obj)
            
            next_btn = soup.find('li', class_='next')
            url = next_btn.find('a')['href'] if next_btn else None
            pages_to_scrape -= 1
        
        messages.success(request, "Нові дані додано до бази.")
        return redirect('index')
    
    return redirect('index')