import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "pipeline.db"
CLEAN_CSV_PATH = BASE_DIR.parent / "task2_cleaning" / "cleaned_data.csv"


def init_db(conn: sqlite3.Connection) -> None:
    conn.execute("""
        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            price REAL NOT NULL DEFAULT 0.0,
            rating TEXT NOT NULL DEFAULT 'Unknown',
            availability TEXT NOT NULL DEFAULT 'Unknown',
            published_date TEXT,
            product_url TEXT NOT NULL UNIQUE,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)


def upsert_listings(conn: sqlite3.Connection, rows: list[dict]) -> int:
    sql = """
        INSERT INTO listings (
            title, price, rating, availability, published_date, product_url, updated_at
        )
        VALUES (
            :title, :price, :rating, :availability, :published_date, :product_url, CURRENT_TIMESTAMP
        )
        ON CONFLICT(product_url) DO UPDATE SET
            title = excluded.title,
            price = excluded.price,
            rating = excluded.rating,
            availability = excluded.availability,
            published_date = excluded.published_date,
            updated_at = CURRENT_TIMESTAMP
    """
    with conn:
        conn.executemany(sql, rows)
    return len(rows)


def load_rows(csv_path: Path) -> list[dict]:
    if not csv_path.exists():
        raise FileNotFoundError(f"Cleaned dataset not found at {csv_path}. Run task2_cleaning/clean_data.py first.")

    rows: list[dict] = []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            url = (r.get("product_url") or "").strip()
            title = (r.get("title") or "").strip()
            if not url or not title:
                continue
            rows.append({
                "title": title,
                "price": float(r.get("price") or 0.0),
                "rating": (r.get("rating") or "Unknown").strip(),
                "availability": (r.get("availability") or "Unknown").strip(),
                "published_date": (r.get("date") or "2026-01-01").strip(),
                "product_url": url,
            })
    return rows


def verify_db(conn: sqlite3.Connection) -> None:
    total = conn.execute("SELECT COUNT(*) FROM listings").fetchone()[0]
    null_titles = conn.execute(
        "SELECT COUNT(*) FROM listings WHERE title IS NULL OR TRIM(title) = ''"
    ).fetchone()[0]
    duplicate_urls = conn.execute(
        "SELECT COUNT(*) FROM (SELECT product_url FROM listings GROUP BY product_url HAVING COUNT(*) > 1)"
    ).fetchone()[0]

    print(f"Verification -> Total rows: {total} | Empty titles: {null_titles} | Duplicate URLs: {duplicate_urls}")
    for row in conn.execute("SELECT id, title, price, rating, published_date FROM listings ORDER BY id LIMIT 5"):
        print(" ", row)


if __name__ == "__main__":
    conn = sqlite3.connect(DB_PATH)
    try:
        init_db(conn)
        records = load_rows(CLEAN_CSV_PATH)
        # Execute upsert twice to verify idempotency
        upsert_listings(conn, records)
        count = upsert_listings(conn, records)
        print(f"Idempotent upsert completed for {count} records into {DB_PATH.name}.")
        verify_db(conn)
    finally:
        conn.close()
