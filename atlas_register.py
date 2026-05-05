import requests
import json

ATLAS_URL = "http://localhost:21000"
AUTH = ("admin", "admin")
HEADERS = {"Content-Type": "application/json", "Accept": "application/json"}

def create_entity(entity_type, name, description, attrs={}):
    payload = {
        "entity": {
            "typeName": entity_type,
            "attributes": {
                "qualifiedName": name,
                "name": name,
                "description": description,
                **attrs
            }
        }
    }
    r = requests.post(
        f"{ATLAS_URL}/api/atlas/v2/entity",
        auth=AUTH, headers=HEADERS,
        data=json.dumps(payload)
    )
    if r.status_code in [200, 201]:
        print(f"  OK : {name}")
    else:
        print(f"  Erreur {r.status_code} : {name} — {r.text[:100]}")

print("Enregistrement pipeline dans Apache Atlas...")

create_entity("DataSet", "fashion.bronze", "Articles bruts MinIO Bronze")
create_entity("DataSet", "fashion.silver", "Articles nettoyes MinIO Silver")
create_entity("DataSet", "fashion.gold", "Tables analytiques PostgreSQL Gold")
create_entity("Process", "fashion.scraper", "Web Scraper Fashion")
create_entity("Process", "fashion.kafka", "Kafka Fashion Stream")
create_entity("Process", "fashion.airflow", "Airflow DAG fashion_pipeline")

print("\nOK Pipeline enregistre dans Atlas !")
print("Ouvre http://localhost:21000 pour voir les entites")