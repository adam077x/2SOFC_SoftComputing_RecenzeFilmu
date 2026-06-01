import time
import json
import random
import os
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

# Konstanty
BASE_URL = 'https://www.csfd.cz'
URL_NEJLEPSI = f'{BASE_URL}/zebricky/filmy/nejlepsi/'
URL_NEJHORSI = f'{BASE_URL}/zebricky/filmy/nejhorsi/'

def get_soup(page, url):
    """Pomocná funkce pro bezpečné stažení stránky pomocí Playwright a vytvoření BeautifulSoup objektu."""
    print(f"Stahuji: {url}")
    # Náhodná prodleva (chováme se jako člověk)
    time.sleep(random.uniform(1.5, 8.5))
    
    try:
        page.goto(url, wait_until='domcontentloaded', timeout=30000)
        
        # Ochrana Anubis může potřebovat chvíli na spuštění a přesměrování.
        # Počkáme, dokud nezmizí "Making sure you're not a bot!" z titulku stránky.
        for _ in range(15):
            title = page.title()
            if "Making sure you're not a bot" not in title and "Oh noes!" not in title:
                break
            time.sleep(1)
            
        content = page.content()
        return BeautifulSoup(content, 'html.parser')
    except PlaywrightTimeoutError:
        print(f"Chyba při stahování {url}: Timeout (stránka se načítala příliš dlouho)")
        return None
    except Exception as e:
        print(f"Chyba při stahování {url}: {e}")
        return None

def get_movie_links(page, list_url, max_movies=5):
    """Získá odkazy na jednotlivé filmy ze žebříčku."""
    soup = get_soup(page, list_url)
    if not soup:
        return []
    
    links = []
    # ČSFD obvykle používá pro názvy filmů ve výpisu třídu 'film-title-name'
    movie_elements = soup.select('a.film-title-name')
    
    for a in movie_elements[:max_movies]:
        href = a.get('href')
        if href:
            full_url = f"{BASE_URL}{href}" if href.startswith('/') else href
            links.append(full_url)
            
    return links

def get_reviews_from_movie(page, movie_url, max_reviews=10):
    """Stáhne texty recenzí z konkrétního filmu."""
    # Odkaz z výpisu obvykle končí '/prehled/'. My chceme záložku '/recenze/'
    review_url = movie_url.replace('/prehled/', '/recenze/')
    if '/recenze/' not in review_url:
        review_url = f"{movie_url}recenze/"
        
    soup = get_soup(page, review_url)
    if not soup:
        return []
        
    reviews = []
    
    # Recenze jsou v elementech <article class="article-review"> 
    # a text je buď v <p> nebo <span> uvnitř
    review_elements = soup.select('article.article-review')

    for article in review_elements:
        if len(reviews) >= max_reviews:
            break
            
        # Někdy je text v <p>, někdy ve <span class="comment">
        text_elements = article.select('p, span.comment')
        for el in text_elements:
            text = el.get_text(strip=True)
            # Ignorujeme příliš krátké výkřiky, chceme věty
            if len(text) > 30: 
                reviews.append(text)
                break # vezmeme jen jeden text za recenzi
            
    return reviews

def main():
    dataset = []
    
    # Počet filmů z každého žebříčku. Nemusí jich být 100, pro začátek zkusíme 10 od obou.
    # Z 10 filmů vytáhneme třeba 5 recenzí, to nám dá 50 + 50 = 100 recenzí na trénování.
    POCET_FILMU = 10
    RECENZI_NA_FILM = 5
    
    print("Spouštím prohlížeč Playwright...")
    with sync_playwright() as p:
        # Spouštíme prohlížeč s viditelným oknem (headless=False)
        # V neviditelném režimu (headless=True) ČSFD detekuje robota daleko agresivněji
        browser = p.chromium.launch(headless=False) 
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            viewport={'width': 1280, 'height': 720}
        )
        page = context.new_page()

        print("\n=== FÁZE A: Získávání odkazů na nejlepší filmy ===")
        nejlepsi_links = get_movie_links(page, URL_NEJLEPSI, max_movies=POCET_FILMU)
        
        print("\n=== FÁZE B: Stahování pozitivních recenzí ===")
        for link in nejlepsi_links:
            texts = get_reviews_from_movie(page, link, max_reviews=RECENZI_NA_FILM)
            for t in texts:
                # Štítek 1 pro pozitivní
                dataset.append({"text": t, "label": 1})
                
        print("\n=== FÁZE A: Získávání odkazů na nejhorší filmy ===")
        nejhorsi_links = get_movie_links(page, URL_NEJHORSI, max_movies=POCET_FILMU)
        
        print("\n=== FÁZE B: Stahování negativních recenzí ===")
        for link in nejhorsi_links:
            texts = get_reviews_from_movie(page, link, max_reviews=RECENZI_NA_FILM)
            for t in texts:
                # Štítek 0 pro negativní
                dataset.append({"text": t, "label": 0})
                
        browser.close()
            
    print(f"\nCelkem získáno recenzí: {len(dataset)}")
    
    # Uložení do JSON
    os.makedirs('data', exist_ok=True)
    out_file = 'data/recenze.json'
    
    with open(out_file, 'w', encoding='utf-8') as f:
        json.dump(dataset, f, ensure_ascii=False, indent=4)
        
    print(f"Data byla úspěšně uložena do souboru: {out_file}.")
    print("Nyní je můžete načíst v hlavním programu pro trénink Perceptronu.")

if __name__ == '__main__':
    main()
