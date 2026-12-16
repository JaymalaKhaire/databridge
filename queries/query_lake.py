import sys
import duckdb
con = duckdb.connect()
con.execute("INSTALL httpfs; LOAD httpfs;")
con.execute("""
SET s3_endpoint='localhost:9000';
SET s3_access_key_id='minioadmin';
SET s3_secret_access_key='minioadmin';
SET s3_use_ssl=false;
SET s3_url_style='path';
""")
# Current state of each table = latest event per key, deleted rows removed
con.execute("""
CREATE VIEW orders_current AS
SELECT id, product, quantity, price FROM (
 SELECT
   CAST(json_extract_string(COALESCE(NULLIF(after,'null'), before), '$.id') AS INT) AS id,
   json_extract_string(after, '$.product') AS product,
   CAST(json_extract_string(after, '$.quantity') AS INT) AS quantity,
   CAST(json_extract_string(after, '$.price') AS DECIMAL(10,2)) AS price,
   op,
   row_number() OVER (
     PARTITION BY json_extract_string(COALESCE(NULLIF(after,'null'), before), '$.id')
     ORDER BY ts_ms DESC
   ) AS rn
 FROM read_parquet('s3://lake/raw/orders/*/*.parquet')
) WHERE rn = 1 AND op <> 'd'
""")
con.execute("""
CREATE VIEW stock_current AS
SELECT product, quantity FROM (
 SELECT
   json_extract_string(COALESCE(NULLIF(after,'null'), before), '$.product') AS product,
   CAST(json_extract_string(after, '$.quantity') AS INT) AS quantity,
   op,
   row_number() OVER (
     PARTITION BY json_extract_string(COALESCE(NULLIF(after,'null'), before), '$.product')
     ORDER BY ts_ms DESC
   ) AS rn
 FROM read_parquet('s3://lake/raw/stock/*/*.parquet')
) WHERE rn = 1 AND op <> 'd'
""")
queries = {
   "All orders (current)": "SELECT * FROM orders_current ORDER BY id",
   "Sales per product": """
       SELECT product, SUM(quantity) AS units, SUM(quantity * price) AS revenue
       FROM orders_current GROUP BY product ORDER BY revenue DESC""",
   "Current stock": "SELECT * FROM stock_current ORDER BY product",
   "Products with low stock (under 60)": "SELECT * FROM stock_current WHERE quantity < 60",
   "Event count by type": """
       SELECT op, COUNT(*) AS events
       FROM read_parquet('s3://lake/raw/orders/*/*.parquet')
       GROUP BY op ORDER BY op""",
}
for title, sql in queries.items():
   print(f"\n=== {title} ===")
   try:
       print(con.execute(sql).fetchdf().to_string(index=False))
   except Exception as e:
       print("error:", e)
