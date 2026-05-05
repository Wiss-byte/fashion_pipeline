from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Ajouter les chemins
sys.path.append("/opt/airflow/dags/../scraper")
sys.path.append("/opt/airflow/dags/../transformations")
sys.path.append("/opt/airflow/dags/../kafka_producer")

# ── Configuration du DAG ───────────────────────────────────
default_args = {
    "owner":            "fashion_team",
    "depends_on_past":  False,
    "start_date":       datetime(2026, 4, 25),
    "retries":          2,
    "retry_delay":      timedelta(minutes=5),
    "email_on_failure": False,
}

dag = DAG(
    dag_id="fashion_pipeline",
    default_args=default_args,
    description="Pipeline Fashion : Scraping → Kafka → MinIO → PostgreSQL",
    schedule_interval="@hourly",      # toutes les heures
    catchup=False,
    tags=["fashion", "pipeline"]
)

# ── Tâche 1 : Scraping ─────────────────────────────────────
def task_scrape(**context):
    from scraper import run_scraper
    articles = run_scraper()
    # Passer les articles à la tâche suivante via XCom
    context["ti"].xcom_push(key="articles", value=articles)
    print(f"✅ {len(articles)} articles scrapés")
    return len(articles)

# ── Tâche 2 : Envoyer vers Kafka ───────────────────────────
def task_kafka(**context):
    from producer import create_producer, send_articles
    articles = context["ti"].xcom_pull(key="articles", task_ids="scrape")
    if not articles:
        print("⚠️ Pas d'articles à envoyer")
        return 0
    producer = create_producer()
    if producer:
        sent = send_articles(producer, articles)
        producer.close()
        return sent
    return 0

# ── Tâche 3 : Bronze → Silver → Gold ──────────────────────
def task_transform(**context):
    from transform import run_transformation
    articles = context["ti"].xcom_pull(key="articles", task_ids="scrape")
    if not articles:
        print("⚠️ Pas d'articles à transformer")
        return 0
    run_transformation(articles)
    return len(articles)

# ── Tâche 4 : Contrôle qualité ─────────────────────────────
def task_quality_check(**context):
    import psycopg2
    conn = psycopg2.connect(
        host="postgres", port=5432,
        database="fashion_dw",
        user="fashion", password="fashion123"
    )
    cur = conn.cursor()

    # Test 1 : articles sans titre
    cur.execute("SELECT COUNT(*) FROM articles WHERE title IS NULL OR title = ''")
    no_title = cur.fetchone()[0]

    # Test 2 : articles sans date
    cur.execute("SELECT COUNT(*) FROM articles WHERE date IS NULL")
    no_date = cur.fetchone()[0]

    # Test 3 : contenu trop court
    cur.execute("SELECT COUNT(*) FROM articles WHERE LENGTH(content) < 50")
    short_content = cur.fetchone()[0]

    # Test 4 : total articles
    cur.execute("SELECT COUNT(*) FROM articles")
    total = cur.fetchone()[0]

    cur.close()
    conn.close()

    print(f"📊 QUALITÉ DES DONNÉES")
    print(f"  Total articles      : {total}")
    print(f"  Sans titre          : {no_title}")
    print(f"  Sans date           : {no_date}")
    print(f"  Contenu trop court  : {short_content}")

    # Échouer si trop d'erreurs
    if no_title > 5 or no_date > 5:
        raise ValueError("❌ Qualité insuffisante !")

    print("✅ Qualité OK !")

# ── Définition des tâches ──────────────────────────────────
t1_scrape = PythonOperator(
    task_id="scrape",
    python_callable=task_scrape,
    dag=dag
)

t2_kafka = PythonOperator(
    task_id="send_to_kafka",
    python_callable=task_kafka,
    dag=dag
)

t3_transform = PythonOperator(
    task_id="transform",
    python_callable=task_transform,
    dag=dag
)

t4_quality = PythonOperator(
    task_id="quality_check",
    python_callable=task_quality_check,
    dag=dag
)

# ── Ordre d'exécution ──────────────────────────────────────
#   scrape → kafka → transform → quality_check
t1_scrape >> t2_kafka >> t3_transform >> t4_quality