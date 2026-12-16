#!/bin/bash
curl -s -X PUT -H "Content-Type: application/json" \
 localhost:8083/connectors/databridge-connector/config -d '{
"connector.class": "io.debezium.connector.postgresql.PostgresConnector",
"database.hostname": "postgres",
"database.port": "5432",
"database.user": "postgres",
"database.password": "postgres",
"database.dbname": "freshmart",
"topic.prefix": "freshmart",
"table.include.list": "public.orders,public.stock",
"plugin.name": "pgoutput",
"decimal.handling.mode": "string"
}'
echo
