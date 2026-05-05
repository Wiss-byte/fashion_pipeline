# Fashion Trends BigData Pipeline 👗

## Description
Plateforme Big Data pour collecter, stocker, transformer et analyser des articles fashion afin d'identifier les tendances médiatiques.

## Architecture
[Sites Fashion] → [Scraper] → [Kafka] → [MinIO Bronze] → [MinIO Silver] → [PostgreSQL Gold] → [Dashboard]
↓
[Apache Atlas]

## Stack Technologique

| Composant | Technologie | Port |
|---|---|---|
| Scraping | Python + BeautifulSoup | - |
| Streaming | Apache Kafka | 9092 |
| Data Lake | MinIO | 9000/9001 |
| Data Warehouse | PostgreSQL | 5433 |
| Orchestration | Apache Airflow | 8080 |
| Gouvernance | Apache Atlas | 21000 |
| Visualisation | Streamlit | 8501 |

## Architecture Médaillon

- **Bronze** : Articles bruts JSON dans MinIO (`bucket: bronze`)
- **Silver** : Articles nettoyés dans MinIO (`bucket: silver`)
  - Suppression balises HTML
  - Normalisation texte
  - Détection langue (EN/FR)
  - Normalisation dates
- **Gold** : Tables analytiques dans PostgreSQL

## Tables PostgreSQL

| Table | Description |
|---|---|
| `articles` | Table principale (23+ articles) |
| `fact_articles_par_jour` | Articles groupés par jour |
| `fact_articles_par_theme` | Articles groupés par catégorie |
| `fact_articles_par_source` | Articles groupés par source/pays |

## Sources de données

- **Business of Fashion** (businessoffashion.com)
- **Who What Wear** (whowhatwear.com)

## Données collectées

- Titre, Auteur, Date, Catégorie, Contenu, Source, URL, Langue

## Qualité des données

- Suppression articles sans titre
- Suppression articles avec contenu < 50 caractères
- Normalisation des dates
- Détection de la langue

## Structure du projet
fashion-trends-bigdata-pipeline/
├── scraper/
│   ├── scraper.py          ← Web scraping
│   └── requirements.txt
├── kafka_producer/
│   └── producer.py         ← Kafka streaming
├── transformations/
│   └── transform.py        ← ETL Bronze→Silver→Gold
├── dags/
│   └── fashion_dag.py      ← Airflow DAG
├── dashboard.py            ← Streamlit Dashboard
├── atlas_register.py       ← Enregistrement Apache Atlas
├── atlas_governance.py     ← Catalogue de métadonnées
├── atlas_catalog.json      ← Catalogue JSON généré
├── scheduler.py            ← Scheduler Python
├── docker-compose.yml      ← Services Docker
└── README.md

## Lancer la pipeline

### 1. Démarrer les services Docker
```bash
docker-compose up -d
docker run -d --name pg_fashion -p 5433:5432 -e POSTGRES_USER=fashion -e POSTGRES_PASSWORD=fashion -e POSTGRES_DB=fashion_dw postgres:15
docker run -d --name apache-atlas -p 21000:21000 sburn/apache-atlas:2.2.0
```

### 2. Démarrer PostgreSQL local
```bash
& "C:\Program Files\PostgreSQL\18\bin\pg_ctl.exe" -D "C:\Program Files\PostgreSQL\18\data" start
```

### 3. Lancer Airflow (WSL)
```bash
export PATH=$PATH:/home/user/.local/bin
export AIRFLOW_HOME=/mnt/c/fashion_pipeline/airflow
airflow standalone
```

### 4. Lancer le Dashboard
```bash
cd C:\fashion_pipeline
streamlit run dashboard.py
```

### 5. Enregistrer dans Atlas
```bash
python atlas_register.py
```

### 6. Lancer la pipeline manuellement
```bash
cd C:\fashion_pipeline\transformations
python transform.py
```

## Interfaces

| Service | URL | Credentials |
|---|---|---|
| MinIO Console | http://localhost:9001 | minioadmin/minioadmin |
| Airflow | http://localhost:8080 | admin/voir airflow/simple_auth_manager_passwords.json.generated |
| Dashboard | http://localhost:8501 | - |
| Apache Atlas | http://localhost:21000 | admin/admin |