import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import time

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
    )
}

# ✅ Ces sites sont accessibles et ont du contenu fashion
SOURCES = [
    {
        "name": "Business of Fashion",
        "url": "https://www.businessoffashion.com/news/",
        "base": "https://www.businessoffashion.com",
        "category": "Fashion Business"
    },
    {
        "name": "Fashionista",
        "url": "https://fashionista.com/",
        "base": "https://fashionista.com",
        "category": "Fashion Trends"
    },
    {
        "name": "Who What Wear",
        "url": "https://www.whowhatwear.com/fashion",
        "base": "https://www.whowhatwear.com",
        "category": "Fashion"
    }
]

def scrape_article(url, source_name, category):
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.text, "html.parser")

        # Titre
        title_tag = soup.find("h1")
        title = title_tag.get_text(strip=True) if title_tag else "Sans titre"
        if len(title) < 5:
            return None

        # Auteur
        author = "Inconnu"
        for selector in [
            {"name": "meta", "attrs": {"name": "author"}},
            {"name": "meta", "attrs": {"property": "article:author"}},
        ]:
            tag = soup.find(selector["name"], selector["attrs"])
            if tag and tag.get("content"):
                author = tag["content"]
                break

        # Date
        date = str(datetime.now())
        date_tag = soup.find("time")
        if date_tag and date_tag.has_attr("datetime"):
            date = date_tag["datetime"]

        # Contenu
        paragraphs = soup.find_all("p")
        content = " ".join(p.get_text(strip=True) for p in paragraphs[:8])
        if len(content) < 50:
            return None

        return {
            "title":      title,
            "author":     author,
            "date":       date,
            "category":   category,
            "content":    content[:1000],   # max 1000 caractères
            "source":     source_name,
            "url":        url,
            "scraped_at": str(datetime.now())
        }

    except Exception as e:
        print(f"    ❌ Timeout/Erreur : {str(e)[:60]}")
        return None


def get_article_links(source):
    try:
        response = requests.get(source["url"], headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, "html.parser")

        # Mots à EXCLURE (pages non-articles)
        EXCLUDE = [
            "about", "contact", "careers", "jobs", "legal", "privacy",
            "terms", "subscribe", "login", "signup", "page/", "topics/",
            "our-journalism", "advertise", "newsletter"
        ]

        links = set()
        for tag in soup.find_all("a", href=True):
            href = tag["href"]

            # Ignorer les liens exclus
            if any(ex in href.lower() for ex in EXCLUDE):
                continue

            if href.startswith("http") and len(href) > 50:
                links.add(href)
            elif href.startswith("/") and len(href) > 20:
                links.add(source["base"] + href)

        domain = source["base"].replace("https://", "").replace("http://", "")
        links = [l for l in links if domain in l]
        links = list(links)[:8]

        print(f"  🔍 {len(links)} liens trouvés")
        return links

    except Exception as e:
        print(f"  ❌ Erreur récupération : {e}")
        return []

def run_scraper():
    all_articles = []

    for source in SOURCES:
        print(f"\n📰 Source : {source['name']}")
        links = get_article_links(source)

        for i, link in enumerate(links):
            print(f"  [{i+1}/{len(links)}] {link[:70]}")
            article = scrape_article(link, source["name"], source["category"])
            if article:
                all_articles.append(article)
                print(f"  ✅ OK : {article['title'][:55]}")
            time.sleep(1)   # pause polie entre chaque requête

    print(f"\n🎯 Total : {len(all_articles)} articles collectés")
    return all_articles


if __name__ == "__main__":
    articles = run_scraper()
    if articles:
        print("\n📄 Premier article :")
        print(json.dumps(articles[0], indent=2, ensure_ascii=False))
    else:
        print("⚠️ Aucun article collecté.")