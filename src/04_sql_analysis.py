"""
Step 04 — Execute SQL Analysis (SQLite)
Loads cleaned NFHS-5 data and reliability flags into SQLite, runs named SQL queries
from sql/named_queries.sql, and exports each query result to outputs/sql_results/*.csv.
"""
import csv
import json
import re
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CLEAN_CSV = BASE_DIR / "data" / "processed" / "nfhs5_clean.csv"
FLAGS_CSV = BASE_DIR / "data" / "processed" / "nfhs5_reliability_flags.csv"
SQL_FILE = BASE_DIR / "sql" / "named_queries.sql"
DB_PATH = BASE_DIR / "data" / "nfhs5_analytics.db"
OUT_DIR = BASE_DIR / "outputs" / "sql_results"

TEXT_COLS = {"district", "state_ut", "region", "literacy_band", "priority_tier"}
INT_COLS = {
    "source_row_id", "is_duplicate_metric_anomaly",
    "suppressed_indicator_count", "low_sample_indicator_count", "valid_indicator_count",
    "households_surveyed", "women_interviewed", "men_interviewed",
    "sex_ratio_total", "sex_ratio_at_birth", "public_delivery_out_of_pocket_cost",
}


def load_csv_to_sqlite(conn: sqlite3.Connection, csv_path: Path, table_name: str, text_cols: set, int_cols: set):
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        rows = list(reader)

    col_defs = []
    for c in header:
        if c in text_cols:
            ctype = "TEXT"
        elif c in int_cols:
            ctype = "INTEGER"
        else:
            ctype = "REAL"
        col_defs.append(f'"{c}" {ctype}')

    conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
    conn.execute(f'CREATE TABLE "{table_name}" ({", ".join(col_defs)})')

    placeholders = ", ".join(["?"] * len(header))
    col_names = ", ".join(f'"{c}"' for c in header)

    typed_rows = []
    for r in rows:
        tr = []
        for c, val in zip(header, r):
            if val == "":
                tr.append(None)
            elif c in text_cols:
                tr.append(val)
            elif c in int_cols:
                tr.append(int(float(val)))
            else:
                tr.append(float(val))
        typed_rows.append(tr)

    conn.executemany(f'INSERT INTO "{table_name}" ({col_names}) VALUES ({placeholders})', typed_rows)
    return len(typed_rows)


def parse_named_queries(sql_text: str):
    pattern = re.compile(r"--\s*\[([A-Za-z0-9_]+)\]\s*\n(.*?);", re.DOTALL)
    return [(m.group(1), m.group(2).strip() + ";") for m in pattern.finditer(sql_text)]


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    n_dist = load_csv_to_sqlite(conn, CLEAN_CSV, "districts", TEXT_COLS, INT_COLS)
    n_flags = load_csv_to_sqlite(
        conn, FLAGS_CSV, "reliability_flags",
        {"state_ut", "district", "indicator", "raw_value", "reliability_flag"},
        {"source_row_id"},
    )
    # Create helpful indexes for fast dashboard/SQL querying
    conn.execute("CREATE INDEX idx_districts_state ON districts(state_ut)")
    conn.execute("CREATE INDEX idx_districts_region ON districts(region)")
    conn.execute("CREATE INDEX idx_districts_anomaly ON districts(is_duplicate_metric_anomaly)")
    conn.execute("CREATE INDEX idx_flags_indicator ON reliability_flags(indicator)")
    conn.commit()

    queries = parse_named_queries(SQL_FILE.read_text(encoding="utf-8"))
    summary = {}

    for name, sql in queries:
        cur = conn.execute(sql)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        out_csv = OUT_DIR / f"{name}.csv"
        with out_csv.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(cols)
            w.writerows(rows)
        summary[name] = {"rows": len(rows), "columns": cols, "output_csv": str(out_csv.relative_to(BASE_DIR)).replace("\\", "/")}
        print(f"  [SQL] {name}: {len(rows)} rows -> {out_csv.name}")

    conn.close()
    (OUT_DIR / "_sql_execution_summary.json").write_text(json.dumps({
        "database": str(DB_PATH.relative_to(BASE_DIR)).replace("\\", "/"),
        "districts_loaded": n_dist,
        "reliability_flags_loaded": n_flags,
        "queries_executed": len(queries),
        "results": summary,
    }, indent=2), encoding="utf-8")
    print(f"SQLite DB created: {DB_PATH} ({n_dist} districts, {n_flags:,} flag rows)")


if __name__ == "__main__":
    main()
