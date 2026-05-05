import json, re
from datetime import datetime
from minio import Minio
from io import BytesIO
from sqlalchemy import create_engine, text

MINIO_ENDPOINT = "localhost:9000"
MINIO_ACCESS_KEY = "minioadmin"
MINIO_SECRET_KEY = "minioadmin"
BUCKET_BRONZE = "bronze"
BUCKET_SILVER = "silver"
DB_URL = "postgresql+psycopg://fashion:fashion@localhost:5433/fashion_dw?sslmode=disable"

def get_engine():
    return create_engine(DB_URL, echo=False)

def save_to_bronze(articles):
    client = Minio(MINIO_ENDPOINT, access_key=MINIO_ACCESS_KEY, secret_key=MINIO_SECRET_KEY, secure=False)
    if not client.bucket_exists(BUCKET_BRONZE):
        client.make_bucket(BUCKET_BRONZE)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fn = f"articles_{ts}.json"
    data = json.dumps(articles, ensure_ascii=False).encode("utf-8")
    client.put_object(BUCKET_BRONZE, fn, BytesIO(data), len(data), content_type="application/json")
    print(f"  OK Bronze : {fn}")

def clean_article(a):
    c = a.copy()
    for f in ["title","content","author"]:
        if c.get(f):
            c[f] = re.sub(r"<[^>]+>", "", c[f]).strip()
    try:
        d = c.get("date","")
        c["date"] = d[:10] if ("T" in d or " " in d) else str(datetime.now().date())
    except:
        c["date"] = str(datetime.now().date())
    ct = c.get("content","").lower()
    if any(w in ct for w in ["the","fashion","trend"]):
        c["language"] = "en"
    elif any(w in ct for w in ["mode","tendance"]):
        c["language"] = "fr"
    else:
        c["language"] = "other"
    return c if len(c.get("content","")) > 50 else None

def save_to_silver(articles):
    client = Minio(MINIO_ENDPOINT, access_key=MINIO_ACCESS_KEY, secret_key=MINIO_SECRET_KEY, secure=False)
    if not client.bucket_exists(BUCKET_SILVER):
        client.make_bucket(BUCKET_SILVER)
    cleaned = [a for a in (clean_article(x) for x in articles) if a]
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    fn = f"cleaned_{ts}.json"
    data = json.dumps(cleaned, ensure_ascii=False).encode("utf-8")
    client.put_object(BUCKET_SILVER, fn, BytesIO(data), len(data), content_type="application/json")
    print(f"  OK Silver : {fn} - {len(cleaned)} articles")
    return cleaned

def init_postgres():
    engine = get_engine()
    with engine.connect() as conn:
        conn.execute(text(
            "CREATE TABLE IF NOT EXISTS articles "
            "(id SERIAL PRIMARY KEY, title TEXT, author TEXT, "
            "date DATE, category TEXT, content TEXT, source TEXT, "
            "url TEXT UNIQUE, language TEXT, scraped_at TIMESTAMP, "
            "inserted_at TIMESTAMP DEFAULT NOW());"
        ))
        conn.execute(text(
            "CREATE TABLE IF NOT EXISTS fact_articles_daily "
            "(id SERIAL PRIMARY KEY, date DATE, source TEXT, "
            "category TEXT, article_count INT, "
            "created_at TIMESTAMP DEFAULT NOW());"
        ))
        conn.commit()
    print("  OK Tables pretes")

def load_to_postgres(articles):
    engine = get_engine()
    inserted = 0
    with engine.connect() as conn:
        for a in articles:
            try:
                r = conn.execute(text(
                    "INSERT INTO articles "
                    "(title,author,date,category,content,source,url,language,scraped_at) "
                    "VALUES (:title,:author,:date,:category,:content,:source,:url,:language,:scraped_at) "
                    "ON CONFLICT (url) DO NOTHING;"
                ), {
                    "title": a.get("title"),
                    "author": a.get("author"),
                    "date": a.get("date"),
                    "category": a.get("category"),
                    "content": a.get("content"),
                    "source": a.get("source"),
                    "url": a.get("url"),
                    "language": a.get("language"),
                    "scraped_at": a.get("scraped_at")
                })
                inserted += r.rowcount
            except Exception as e:
                print(f"  Erreur : {e}")
        conn.commit()
    print(f"  OK PostgreSQL : {inserted} inseres")
    return inserted

def run_transformation(articles):
    print("TRANSFORMATION - Architecture Medallion")
    print("=" * 45)
    print("BRONZE...")
    save_to_bronze(articles)
    print("SILVER...")
    cleaned = save_to_silver(articles)
    print("GOLD...")
    init_postgres()
    load_to_postgres(cleaned)
    print("Pipeline termine!")
    return cleaned

if __name__ == "__main__":
    import sys
    sys.path.append(r"C:\fashion_pipeline\scraper")
    from scraper import run_scraper

    print("Scraping des articles fashion...")
    articles = run_scraper()

    if articles:
        run_transformation(articles)
    else:
        print("Aucun article collecte.")