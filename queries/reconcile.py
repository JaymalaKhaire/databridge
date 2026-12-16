import duckdb
import psycopg2
DB = dict(host="localhost", port=5433, dbname="freshmart",
         user="postgres", password="postgres")
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute("""
SET s3_endpoint='localhost:9000';
SET s3_access_key_id='minioadmin';
SET s3_secret_access_key='minioadmin';
SET s3_use_ssl=false;
SET s3_url_style='path';
""")

def pg_count(table):
   with psycopg2.connect(**DB) as conn:
       with conn.cursor() as cur:
           cur.execute(f"SELECT COUNT(*) FROM {table}")
           return cur.fetchone()[0]

def lake_count(table, key):
   sql = f"""
   SELECT COUNT(*) FROM (
     SELECT op, row_number() OVER (
       PARTITION BY json_extract_string(COALESCE(NULLIF(after,'null'), before), '$.{key}')
       ORDER BY ts_ms DESC) AS rn
     FROM read_parquet('s3://lake/raw/{table}/*/*.parquet')
   ) WHERE rn = 1 AND op <> 'd'
   """
   try:
       return con.execute(sql).fetchone()[0]
   except Exception:
       return 0

print(f"{'table':10} {'postgres':>9} {'lake':>6}  status")
for table, key in [("orders", "id"), ("stock", "product")]:
   p, l = pg_count(table), lake_count(table, key)
   print(f"{table:10} {p:>9} {l:>6}  {'OK' if p == l else 'MISMATCH'}")
