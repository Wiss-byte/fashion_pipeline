import json
import os
from datetime import datetime
from sqlalchemy import create_engine, text

DB_URL = "postgresql+psycopg://fashion:fashion@localhost:5433/fashion_dw?sslmode=disable"

# ════════════════════════════════════════════════════════
# CATALOGUE DE METADONNEES - Simulation Apache Atlas
# ════════════════════════════════════════════════════════

def get_db_stats():
    """Récupère les statistiques de la base de données."""
    engine = create_engine(DB_URL)
    stats = {}
    with engine.connect() as conn:
        stats["total_articles"] = conn.execute(text("SELECT COUNT(*) FROM articles")).scalar()
        stats["sources"] = [r[0] for r in conn.execute(text("SELECT DISTINCT source FROM articles"))]
        stats["categories"] = [r[0] for r in conn.execute(text("SELECT DISTINCT category FROM articles"))]
        stats["languages"] = [r[0] for r in conn.execute(text("SELECT DISTINCT language FROM articles"))]
        stats["date_range"] = conn.execute(text("SELECT MIN(date), MAX(date) FROM articles")).fetchone()
    return stats

def generate_catalog():
    """Génère le catalogue de métadonnées."""
    print("Génération du catalogue Atlas...")
    
    try:
        stats = get_db_stats()
    except:
        stats = {"total_articles": "N/A", "sources": [], "categories": [], "languages": []}

    catalog = {
        "metadata": {
            "generated_at": str(datetime.now()),
            "version": "1.0",
            "project": "Fashion Trends Pipeline"
        },

        "entities": {
            "scraper": {
                "type": "Process",
                "name": "Fashion Web Scraper",
                "description": "Collecte automatique d articles fashion",
                "technology": "Python + BeautifulSoup",
                "sources": [
                    "https://www.businessoffashion.com",
                    "https://www.whowhatwear.com"
                ],
                "output": "Raw JSON articles",
                "schedule": "Toutes les heures via Airflow"
            },

            "kafka": {
                "type": "DataStream",
                "name": "Kafka Fashion Stream",
                "description": "Streaming des articles en temps reel",
                "technology": "Apache Kafka",
                "topic": "fashion-articles",
                "broker": "localhost:9092",
                "input": "Web Scraper",
                "output": "MinIO Bronze"
            },

            "minio_bronze": {
                "type": "DataSet",
                "name": "Bronze Layer",
                "description": "Articles bruts non transformes",
                "technology": "MinIO",
                "bucket": "bronze",
                "format": "JSON",
                "location": "localhost:9000/bronze",
                "input": "Kafka Stream",
                "output": "MinIO Silver"
            },

            "minio_silver": {
                "type": "DataSet",
                "name": "Silver Layer",
                "description": "Articles nettoyes et normalises",
                "technology": "MinIO",
                "bucket": "silver",
                "format": "JSON",
                "location": "localhost:9000/silver",
                "transformations": [
                    "Suppression balises HTML",
                    "Normalisation texte",
                    "Detection langue",
                    "Normalisation dates"
                ],
                "input": "Bronze Layer",
                "output": "PostgreSQL Gold"
            },

            "postgres_gold": {
                "type": "DataSet",
                "name": "Gold Layer - Data Warehouse",
                "description": "Tables analytiques pour analyse decisionnelle",
                "technology": "PostgreSQL",
                "database": "fashion_dw",
                "host": "localhost:5433",
                "tables": {
                    "articles": {
                        "description": "Table principale des articles",
                        "columns": ["id", "title", "author", "date", "category",
                                   "content", "source", "url", "language", "scraped_at"],
                        "row_count": stats.get("total_articles", "N/A")
                    },
                    "fact_articles_par_jour": {
                        "description": "Articles groupes par jour",
                        "columns": ["date", "nb_articles"]
                    },
                    "fact_articles_par_theme": {
                        "description": "Articles groupes par theme",
                        "columns": ["category", "nb_articles"]
                    },
                    "fact_articles_par_source": {
                        "description": "Articles groupes par source et pays",
                        "columns": ["source", "nb_articles", "pays"]
                    }
                },
                "input": "Silver Layer"
            },

            "airflow": {
                "type": "Process",
                "name": "Airflow Orchestrator",
                "description": "Orchestration automatique du pipeline",
                "technology": "Apache Airflow",
                "dag_id": "fashion_pipeline",
                "schedule": "@hourly",
                "tasks": [
                    "scrape_and_transform",
                    "send_to_kafka"
                ],
                "ui": "http://localhost:8080"
            },

            "dashboard": {
                "type": "DataVisualization",
                "name": "Fashion Trends Dashboard",
                "description": "Visualisation des tendances fashion",
                "technology": "Streamlit",
                "url": "http://localhost:8501",
                "charts": [
                    "Articles par source",
                    "Distribution par langue",
                    "Evolution par jour",
                    "Top categories",
                    "Mots cles frequents"
                ]
            }
        },

        "lineage": [
            "Web Sources → Scraper → Kafka → MinIO Bronze → MinIO Silver → PostgreSQL Gold → Dashboard"
        ],

        "data_quality": {
            "checks": [
                {"name": "Article sans titre", "status": "active"},
                {"name": "Date manquante", "status": "active"},
                {"name": "Contenu trop court", "status": "active"}
            ],
            "dimensions": ["Completude", "Coherence", "Validite"]
        },

        "statistics": {
            "total_articles": stats.get("total_articles", "N/A"),
            "sources": stats.get("sources", []),
            "categories": stats.get("categories", []),
            "languages": stats.get("languages", [])
        }
    }

    # Sauvegarder le catalogue
    output_path = r"C:\fashion_pipeline\atlas_catalog.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(catalog, f, ensure_ascii=False, indent=2)

    print(f"Catalogue genere : {output_path}")
    print(f"Total articles   : {stats.get('total_articles', 'N/A')}")
    print(f"Sources          : {stats.get('sources', [])}")
    print(f"Langues          : {stats.get('languages', [])}")
    print("\nLineage :")
    print("  Web Sources → Scraper → Kafka → MinIO Bronze → Silver → PostgreSQL → Dashboard")
    print("\nOK Gouvernance terminee !")

if __name__ == "__main__":
    generate_catalog()