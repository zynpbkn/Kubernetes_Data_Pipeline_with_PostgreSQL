import os
import time
import pandas as pd
from typing import Optional
from sqlmodel import SQLModel, Field, create_engine, Session
from dotenv import load_dotenv

load_dotenv()

URL = "https://raw.githubusercontent.com/erkansirin78/datasets/refs/heads/master/dirty_store_transactions_1k.csv"

# -------------------------
# Database Model
# -------------------------
class Transaction(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    store_id: str
    store_location: str
    product_category: str
    product_id: int
    mrp: float
    cp: float
    discount: float
    sp: float
    date: str


# -------------------------
# Database Connection
# -------------------------
def get_engine():
    db_host = os.getenv("POSTGRES_HOST", "postgres-service")
    db_port = os.getenv("POSTGRES_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "retaildb")
    db_user = os.getenv("POSTGRES_USER", "postgres")
    db_password = os.getenv("POSTGRES_PASSWORD", "password")

    conn_string = (
        f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    )
    return create_engine(conn_string)


# -------------------------
# Wait for PostgreSQL
# -------------------------
def wait_for_postgres(engine, retries=30):
    for i in range(retries):
        try:
            with engine.connect():
                print(f"PostgreSQL ready after {i+1} attempts")
                return True
        except Exception:
            print(f"Attempt {i+1}: PostgreSQL not ready, waiting...")
            time.sleep(5)
    return False


# -------------------------
# Clean Data
# -------------------------
def clean_data():
    print(f"Downloading CSV from {URL}...")
    df = pd.read_csv(URL)

    print("Cleaning data...")

    # Sütun adlarını küçük harfe çevir
    df.columns = df.columns.str.lower()

    # STORE_LOCATION: özel karakterleri kaldır
    df["store_location"] = df["store_location"].str.replace(
        r"[^a-zA-Z\s]", "", regex=True
    ).str.strip()

    # PRODUCT_ID: harfleri kaldır, int'e çevir
    df["product_id"] = (
        df["product_id"]
        .astype(str)
        .str.replace(r"[^\d]", "", regex=True)
        .astype(int)
    )

    # Fiyat sütunlarından $ kaldır
    for col in ["mrp", "cp", "discount", "sp"]:
        df[col] = df[col].astype(str).str.replace("$", "", regex=False).astype(float)

    print(f"Cleaned {len(df)} records.")
    return df


# -------------------------
# Insert Data
# -------------------------
def insert_data(df):
    engine = get_engine()

    if not wait_for_postgres(engine):
        print("Database connection failed.")
        exit(1)

    SQLModel.metadata.create_all(engine)

    print("Inserting data...")
    with Session(engine) as session:
        for _, row in df.iterrows():
            transaction = Transaction(
                store_id=row["store_id"],
                store_location=row["store_location"],
                product_category=row["product_category"],
                product_id=row["product_id"],
                mrp=row["mrp"],
                cp=row["cp"],
                discount=row["discount"],
                sp=row["sp"],
                date=str(row["date"]),
            )
            session.add(transaction)

        session.commit()

    print(f"{len(df)} records inserted successfully.")


# -------------------------
# Main
# -------------------------
if __name__ == "__main__":
    df = clean_data()
    insert_data(df)