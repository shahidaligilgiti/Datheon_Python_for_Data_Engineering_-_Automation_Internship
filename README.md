# Datheon Python for Data Engineering & Automation Internship

This repository contains completed deliverables for **Task 1 (Autonomous Web Scraper & Data Extractor)**, **Task 2 (Automated Data Cleaning & Schema Transformation)**, and **Task 3 (Relational Database Auto-Ingestion & Upsert Engine)**.

## Folder Structure

```text
Datheon_Python_for_Data_Engineering_&_Automation_Internship/
├── README.md
├── requirements.txt
├── task1_web_scraper/
│   ├── scraper.py
│   ├── scraped_data.csv
│   └── scraped_data.json
├── task2_cleaning/
│   ├── clean_data.py
│   ├── cleaned_data.csv
│   └── data_validation.log
└── task3_db_upsert/
    ├── upsert_loader.py
    └── pipeline.db
```

## Task Summaries

### Task 1: Autonomous Web Scraper & Data Extractor (`task1_web_scraper/`)
- **`scraper.py`**: Navigates paginated listings using `requests` with custom `User-Agent` headers, exponential retry/exception handling, and `BeautifulSoup` parsing (with an offline fallback generator if network access is unavailable), exporting 100+ structured records to `scraped_data.csv` and `scraped_data.json`.

### Task 2: Automated Data Cleaning & Schema Transformation (`task2_cleaning/`)
- **`clean_data.py`**: Ingests `task1_web_scraper/scraped_data.csv`, strips whitespace, normalizes currency strings into floating-point prices, imputes missing numeric values, standardizes dates to `YYYY-MM-DD`, deduplicates records by `product_url`, enforces strict column types, and outputs `cleaned_data.csv` and `data_validation.log`.

### Task 3: Relational Database Auto-Ingestion & Upsert Engine (`task3_db_upsert/`)
- **`upsert_loader.py`**: Connects to SQLite (`pipeline.db`), creates the `listings` schema with a primary key and `UNIQUE` constraint on `product_url`, performs idempotent `INSERT ... ON CONFLICT(product_url) DO UPDATE` upserts inside atomic transactions, and runs verification checks.

## Quickstart

```bash
pip install -r requirements.txt
python3 task1_web_scraper/scraper.py
python3 task2_cleaning/clean_data.py
python3 task3_db_upsert/upsert_loader.py
```
