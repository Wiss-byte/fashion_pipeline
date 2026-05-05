import json
import sys
import os
from kafka import KafkaProducer
from datetime import datetime

sys.path.append(r"C:\fashion_pipeline\scraper")
from scraper import run_scraper

KAFKA_BROKER = "localhost:9092"
TOPIC = "fashion-articles"

def create_producer():
    try:
        producer = KafkaProducer(
            bootstrap_servers=KAFKA_BROKER,
            value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
            acks="all",
            retries=3,
            request_timeout_ms=10000
        )
        print("OK Connecte a Kafka !")
        return producer
    except Exception as e:
        print(f"Erreur Kafka : {e}")
        return None

def send_articles(producer, articles):
    sent = 0
    for article in articles:
        try:
            key = article.get("source", "unknown")
            future = producer.send(TOPIC, key=key, value=article)
            future.get(timeout=10)
            sent += 1
            print(f"  [{sent}] Envoye : {article['title'][:55]}")
        except Exception as e:
            print(f"  Erreur envoi : {e}")
    producer.flush()
    print(f"\nOK {sent}/{len(articles)} articles envoyes vers Kafka !")
    return sent

if __name__ == "__main__":
    print("KAFKA PRODUCER - Fashion Pipeline")
    print("=" * 40)
    print("Scraping articles...")
    articles = run_scraper()

    if not articles:
        print("Aucun article collecte.")
        sys.exit(1)

    print(f"\nConnexion a Kafka ({KAFKA_BROKER})...")
    producer = create_producer()

    if producer:
        send_articles(producer, articles)
        producer.close()
    else:
        print("Kafka non disponible !")
        with open("articles_backup.json", "w", encoding="utf-8") as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)
        print("Articles sauvegardes dans articles_backup.json")