# Kubernetes Data Pipeline with PostgreSQL

A data pipeline that downloads retail transaction data from a URL, cleans it, and stores it in PostgreSQL running on Kubernetes.

---

## 📁 Project Structure

```
hw_week_04/
├── data_cleaner.py            # Main Python application
├── .env                       # Environment variables (not pushed to git)
├── .env.example               # Environment variables template
├── .gitignore
├── Dockerfile                 # Multi-stage build
├── requirements.txt           # Python dependencies
├── pyproject.toml             # UV configuration
├── postgres_deployment.yaml   # PostgreSQL Deployment + Service
├── app_pod.yaml               # Application Pod
└── README.md
```

---

## 🛠️ Tech Stack

- **Python 3.12**
- **pandas** — data cleaning
- **SQLModel + psycopg2** — PostgreSQL ORM
- **UV** — dependency management
- **Docker** — multi-stage containerization
- **Kubernetes** — orchestration

---

## ⚙️ Setup

### 1. Create and activate virtual environment with UV

```bash
uv init .
source .venv/bin/activate
```

### 2. Install dependencies

```bash
uv add -r requirements.txt
```

---

## 🐳 Docker

### Multi-stage Dockerfile

The Dockerfile uses two stages:

- **base** — installs Python dependencies with `pip install --prefix=/install`
- **production** — copies installed packages, runs as non-root user (`appuser`, UID 1000)

```dockerfile
FROM python:3.12-slim AS base
# installs dependencies

FROM python:3.12-slim AS production
# copies app files into /app
# runs as non-root appuser
CMD ["python", "data_cleaner.py"]
```

### Build the image

```bash
docker build --target production -t data-cleaner:v2 .
```

---

## ☸️ Kubernetes

### 1. Deploy PostgreSQL

```bash
kubectl apply -f postgres_deployment.yaml
```

This creates:
- A `postgres:15` Deployment with `retaildb` database
- A `postgres-service` Service on port 5432

### 2. Verify PostgreSQL is running

```bash
kubectl get all
kubectl get pod -w
kubectl exec -it postgres-deployment-68d566d6bf-bjzpg -- psql -U postgres -d retaildb
kubectl get svc
```

### 3. Run the data pipeline

```bash
kubectl apply -f app_pod.yaml
```

### 4. Check logs

```bash
kubectl logs data-cleaner
```

Expected output:
```
Downloading CSV from URL...
Cleaning data...
Cleaned 1000 records.
PostgreSQL ready after 1 attempts
Inserting data...
1000 records inserted successfully.
```

---

## 🗄️ Verify Data in PostgreSQL

```bash
# Connect to PostgreSQL pod
kubectl exec -it <postgres-pod-name> -- psql -U postgres -d retaildb

# List databases
\l

# List tables
\dt

# Check record count
SELECT COUNT(*) FROM transaction;

# Preview data
SELECT * FROM transaction LIMIT 10;
```

---

## 🧹 Data Cleaning

Raw data source:
```
https://raw.githubusercontent.com/erkansirin78/datasets/refs/heads/master/dirty_store_transactions_1k.csv
```

| Column | Issue | Fix |
|---|---|---|
| `STORE_LOCATION` | Special characters: `New York*`, `Denver(`, `Washington%`, `Houston+` | Regex: remove non-alphabetic characters |
| `PRODUCT_ID` | Contains letters: `90175476N`, `82397155T` | Regex: remove letters, cast to int |
| `MRP`, `CP`, `DISCOUNT`, `SP` | Dollar sign: `$38`, `$25.84` | Remove `$`, cast to float |

### Before cleaning:
```
New York*   → New York
Denver(     → Denver
Washington% → Washington
90175476N   → 90175476
$38         → 38.0
```

### After cleaning (PostgreSQL output):
```
 id | store_id | store_location | product_id |  mrp  |
----+----------+----------------+------------+-------+
  1 | YR1475   | New York       |   90175476 |  38.0 |
  9 | BE4797   | Houston        |   82397155 |  26.0 |
```

---

## ✅ Success Criteria

- [x] Application runs without errors
- [x] Data is cleaned (no special characters in store locations)
- [x] 1000 records inserted into PostgreSQL
- [x] Container runs as non-root user (`appuser`)
- [x] Multi-stage Dockerfile
- [x] CSV data downloaded automatically from URL

---

## 🔐 Environment Variables

| Variable | Description | Default |
|---|---|---|
| `POSTGRES_HOST` | PostgreSQL service address | `postgres-service` |
| `POSTGRES_PORT` | PostgreSQL port | `5432` |
| `POSTGRES_DB` | Database name | `retaildb` |
| `POSTGRES_USER` | Database user | `postgres` |
| `POSTGRES_PASSWORD` | Database password | `password` |

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```
