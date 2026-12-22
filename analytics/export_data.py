"""
export_data.py - copies REAL marketplace data from the CollabConnect MySQL database
into the CSVs that analytics/dashboard.py reads.

    python analytics/export_data.py          # export
    python analytics/export_data.py --list   # show tables, row counts and columns

Settings (PowerShell, this terminal session only - nothing is saved to a file):
    $env:DB_USER='root'
    $env:DB_PASSWORD='your_password'
    $env:DB_NAME='collabconnect'        # the marketplace database (default)

Only the database in DB_NAME is read, and only these tables: brands, campaigns,
collaborations, payments. Emails, password hashes and other personal columns are NOT exported.
Nothing is invented: an empty table is skipped and the dashboard keeps saying
"waiting for data". Do NOT run database/seed.sql first - that fills the tables with dummy rows.
"""
import os
import sys
from getpass import getpass
from pathlib import Path

import pandas as pd
import pymysql

DB_NAME = os.getenv("DB_NAME", "collabconnect")
SYSTEM_DBS = {"information_schema", "mysql", "performance_schema", "sys"}
OUT_DIR = Path(__file__).parent / "data" / "processed"

# csv file -> (tables that must exist, SQL). Column names match database/schema.sql.
EXPORTS = {
    "brands.csv": (["brands"], """
        SELECT b.brand_id, b.brand_name, b.industry, b.location, b.created_at
        FROM brands b"""),
    "campaigns.csv": (["campaigns", "brands"], """
        SELECT c.campaign_id, c.brand_id, b.brand_name, c.title, c.niche, c.platform,
               c.budget_min, c.budget_max, c.status, c.start_date, c.end_date, c.created_at
        FROM campaigns c
        LEFT JOIN brands b ON b.brand_id = c.brand_id"""),
    "collaborations.csv": (["collaborations"], """
        SELECT co.collaboration_id, co.campaign_id, co.influencer_id,
               co.proposed_amount, co.agreed_amount, co.status, co.created_at
        FROM collaborations co"""),
    "transactions.csv": (["payments", "collaborations", "campaigns", "brands"], """
        SELECT p.payment_id, p.collaboration_id, co.campaign_id, c.title AS campaign_title,
               b.brand_name, p.amount, p.commission_amount, p.influencer_amount,
               p.payment_method, p.status, p.payment_date
        FROM payments p
        LEFT JOIN collaborations co ON co.collaboration_id = p.collaboration_id
        LEFT JOIN campaigns c ON c.campaign_id = co.campaign_id
        LEFT JOIN brands b ON b.brand_id = c.brand_id"""),
}


def connect():
    if DB_NAME.lower() in SYSTEM_DBS:
        sys.exit(f"Refusing to read system database '{DB_NAME}'. "
                 "Set DB_NAME to the marketplace database.")
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD") or getpass("MySQL password: "),
        database=DB_NAME,
    )


def list_tables(cur):
    cur.execute("SHOW TABLES")
    return [r[0] for r in cur.fetchall()]


def show_overview(cur, tables, with_columns):
    print(f"Database '{DB_NAME}' has {len(tables)} table(s):")
    for t in tables:
        cur.execute(f"SELECT COUNT(*) FROM `{t}`")
        print(f"  - {t}: {cur.fetchone()[0]} rows")
        if with_columns:
            cur.execute(f"SHOW COLUMNS FROM `{t}`")
            for col in cur.fetchall():
                print(f"        {col[0]}  ({col[1]})")


def export_all(cur, tables):
    have = {t.lower() for t in tables}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    written = 0
    print()
    for fname, (needs, sql) in EXPORTS.items():
        missing = [t for t in needs if t not in have]
        if missing:
            print(f"SKIP {fname}: table(s) missing in '{DB_NAME}': {', '.join(missing)}")
            continue
        try:
            cur.execute(sql)
            rows = cur.fetchall()
        except pymysql.MySQLError as e:
            print(f"SKIP {fname}: query failed ({e}). Run with --list and compare the "
                  "columns with database/schema.sql.")
            continue
        if not rows:
            print(f"SKIP {fname}: no rows yet")
            continue
        cols = [c[0] for c in cur.description]
        pd.DataFrame(rows, columns=cols).to_csv(OUT_DIR / fname, index=False)
        print(f"OK   {fname}: {len(rows)} rows")
        written += 1

    print()
    if written:
        print(f"{written} file(s) written to {OUT_DIR}. Refresh the dashboard (press R).")
    else:
        print("Nothing exported. The tables exist but have no rows, or the database is "
              "not the marketplace one. Create real records through the CollabConnect app, "
              "then run this again.")


def main():
    conn = connect()
    cur = conn.cursor()
    tables = list_tables(cur)
    show_overview(cur, tables, with_columns="--list" in sys.argv)
    if "--list" not in sys.argv:
        export_all(cur, tables)
    conn.close()


if __name__ == "__main__":
    main()