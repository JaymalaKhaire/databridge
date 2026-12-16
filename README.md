<<<<<<< HEAD
# databridge
=======
# DataBridge - mini on-prem data platform
Moves data from sources into a data lake in near real time, using only
open-source tools (no managed cloud services).
## Architecture
Push API (FastAPI) --+
                    +--> Postgres --> Debezium (CDC) --> Kafka --> Python writer --> MinIO (Parquet) --> DuckDB SQL
Pull job (CSV) ------+
## Components
- connectors/push_api.py : receives orders over HTTP, validates, saves to Postgres
- connectors/pull_job.py : fetches supplier stock on a schedule (sources.yaml)
- Debezium + Kafka       : capture every insert/update/delete
- consumer/lake_writer.py: writes events to Parquet in MinIO, partitioned by table and date
- queries/query_lake.py  : current-state views and sample queries with DuckDB
- queries/reconcile.py   : compares Postgres with the lake
## How to run
1. docker compose up -d
2. ./connectors/register_debezium.sh
3. uvicorn connectors.push_api:app --port 8080
4. python connectors/pull_job.py
5. python consumer/lake_writer.py
6. python queries/query_lake.py
## Failure test
Debezium was stopped, 10 orders were inserted, Debezium was restarted,
and reconcile.py showed Postgres and the lake matched again (no data loss).
## How I would scale it
- More Kafka partitions and consumers in a group
- Compact small Parquet files; consider Apache Iceberg for table management
- Monitoring and alerts on connector status and consumer lag
- Add new sources by adding an entry in sources.yaml
>>>>>>> 9c08415 (Add README)
