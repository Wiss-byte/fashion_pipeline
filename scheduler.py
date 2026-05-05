import sys
import time
import schedule
from datetime import datetime

sys.path.append(r"C:\fashion_pipeline\scraper")
sys.path.append(r"C:\fashion_pipeline\transformations")

from scraper import run_scraper
from transform import run_transformation

def run_pipeline():
    print("\n" + "=" * 50)
    print(f"PIPELINE START : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    try:
        articles = run_scraper()
        if articles:
            run_transformation(articles)
            print(f"OK Pipeline terminee : {len(articles)} articles traites")
        else:
            print("Aucun article collecte")
    except Exception as e:
        print(f"Erreur pipeline : {e}")

# Lancer immediatement au démarrage
print("FASHION PIPELINE SCHEDULER")
print("Lance toutes les heures automatiquement")
print("Ctrl+C pour arreter")
run_pipeline()

# Puis toutes les heures
schedule.every(1).hours.do(run_pipeline)

while True:
    schedule.run_pending()
    time.sleep(60)