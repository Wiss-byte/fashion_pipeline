## Composants

| Composant | Technologie | Rôle |
|---|---|---|
| Scraping | Python + BeautifulSoup | Collecte articles |
| Streaming | Apache Kafka | Ingestion temps réel |
| Data Lake | MinIO | Stockage Bronze/Silver |
| Data Warehouse | PostgreSQL | Stockage Gold |
| Orchestration | Apache Airflow | Planification @hourly |
| Visualisation | Streamlit | Dashboard |

## Architecture Médaillon

- **Bronze** : Articles bruts JSON dans MinIO
- **Silver** : Articles nettoyés (HTML supprimé, langue détectée)
- **Gold** : Tables analytiques dans PostgreSQL

## Tables PostgreSQL

- `articles` : Table principale
- `fact_articles_par_jour` : Articles par jour
- `fact_articles_par_theme` : Articles par catégorie
- `fact_articles_par_source` : Articles par source/pays

## Qualité des données

- Suppression articles sans titre
- Suppression articles sans contenu (< 50 chars)
- Normalisation des dates
- Détection de la langue

## Lancer la pipeline

### 1. Démarrer les services
```bash
docker-compose up -d
```

### 2. Lancer Airflow (WSL)
```bash
export PATH=$PATH:/home/user/.local/bin
export AIRFLOW_HOME=/mnt/c/fashion_pipeline/airflow
airflow standalone
```

### 3. Lancer le Dashboard
```bash
streamlit run dashboard.py
```

## Sources de données

- Business of Fashion (businessoffashion.com)
- Who What Wear (whowhatwear.com)

## Données collectées

- Titre, Auteur, Date, Catégorie, Contenu, Source, URL, Langue