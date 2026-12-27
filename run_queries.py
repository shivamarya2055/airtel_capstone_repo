import re, sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "care.db"
SQL_PATH = ROOT / "queries.sql"
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sql_text = SQL_PATH.read_text(encoding="utf-8")
blocks = re.findall(r"--\s*name:\s*(\w+)\s*(.*?)(?=\n--\s*name:|\Z)", sql_text, flags=re.S)

con = sqlite3.connect(DB_PATH)
try:
    for name, stmt in blocks:
        stmt = stmt.strip()
        if not stmt:
            continue
        df = pd.read_sql_query(stmt, con)
        out_file = OUT_DIR / f"sql_{name}.csv"
        df.to_csv(out_file, index=False)
        print(f"{name}: {len(df)} rows -> {out_file.name}")
finally:
    con.close()
