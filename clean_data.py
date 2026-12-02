import logging
import re
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_CSV = BASE_DIR.parent / "task1_web_scraper" / "scraped_data.csv"
CLEAN_CSV = BASE_DIR / "cleaned_data.csv"
LOG_FILE = BASE_DIR / "data_validation.log"

logging.basicConfig(
    filename=str(LOG_FILE),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def parse_price(value: object) -> float | None:
    if pd.isna(value):
        return None
    cleaned = re.sub(r"[^0-9.]", "", str(value))
    if not cleaned or cleaned == ".":
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def run_cleaning() -> pd.DataFrame:
    if not RAW_CSV.exists():
        raise FileNotFoundError(f"Input file not found at {RAW_CSV}. Run task1_web_scraper/scraper.py first.")

    df = pd.read_csv(RAW_CSV)
    logging.info("Loaded %d raw rows from %s", len(df), RAW_CSV)

    # 1. Drop empty rows and trim string whitespace
    df = df.dropna(how="all").copy()
    for col in df.select_dtypes(include="object").columns:
        df[col] = (
            df[col]
            .astype(str)
            .str.strip()
            .replace({"": None, "nan": None, "None": None, "N/A": None})
        )

    # 2. Normalize currency strings to float and impute missing prices
    df["price"] = df["price_raw"].apply(parse_price)
    missing_prices = int(df["price"].isna().sum())
    if missing_prices:
        median_price = df["price"].median()
        fill_val = float(median_price) if pd.notna(median_price) else 0.0
        df["price"] = df["price"].fillna(fill_val)
        logging.warning("Imputed %d missing prices using median %.2f", missing_prices, fill_val)

    # 3. Normalize dates to ISO YYYY-MM-DD
    date_col = "scraped_date" if "scraped_date" in df.columns else "date"
    parsed_dates = pd.to_datetime(df[date_col], format="mixed", errors="coerce")
    bad_dates = int(parsed_dates.isna().sum())
    if bad_dates:
        logging.warning("Found %d invalid dates; defaulting to 2026-01-01", bad_dates)
    df["date"] = parsed_dates.dt.strftime("%Y-%m-%d").fillna("2026-01-01")

    # 4. Fill missing categorical fields and deduplicate by product_url
    df["rating"] = df["rating"].fillna("Unknown")
    df["availability"] = df["availability"].fillna("Unknown")
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["product_url"], keep="first").copy()
    logging.info("Removed %d duplicate records", before_dedup - len(df))

    # 5. Enforce schema and column order
    df = df[df["title"].notna() & df["product_url"].notna()].copy()
    df["title"] = df["title"].astype(str)
    df["price"] = df["price"].astype(float).round(2)
    df = df[["title", "price", "rating", "availability", "date", "product_url"]]

    # 6. Validation assertions
    assert len(df) > 0, "Output dataset cannot be empty"
    assert (df["price"] >= 0).all(), "Negative prices are not allowed"

    df.to_csv(CLEAN_CSV, index=False)
    logging.info("Saved %d clean records to %s", len(df), CLEAN_CSV.name)
    return df


if __name__ == "__main__":
    cleaned = run_cleaning()
    print(f"Cleaned {len(cleaned)} records -> {CLEAN_CSV.name} (log: {LOG_FILE.name})")
