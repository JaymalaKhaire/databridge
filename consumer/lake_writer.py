
import json, os, tempfile, time, uuid

from datetime import datetime, timezone

import boto3

import pyarrow as pa

import pyarrow.parquet as pq

from confluent_kafka import Consumer

TOPICS = ["freshmart.public.orders", "freshmart.public.stock"]

BUCKET = "lake"

BATCH_SIZE = 20

BATCH_SECONDS = 10

s3 = boto3.client(

    "s3",

    endpoint_url="http://localhost:9000",

    aws_access_key_id="minioadmin",

    aws_secret_access_key="minioadmin",

    region_name="us-east-1",

)

try:

    s3.head_bucket(Bucket=BUCKET)

except Exception:

    s3.create_bucket(Bucket=BUCKET)

consumer = Consumer({

    "bootstrap.servers": "localhost:29092",

    "group.id": "lake-writer",

    "auto.offset.reset": "earliest",

    "enable.auto.commit": False,

})

consumer.subscribe(TOPICS)


def flush(batch):

    groups = {}

    for table, date, row in batch:

        groups.setdefault((table, date), []).append(row)

    for (table, date), rows in groups.items():

        path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}.parquet")

        pq.write_table(pa.Table.from_pylist(rows), path)

        key = f"raw/{table}/date={date}/{uuid.uuid4()}.parquet"

        s3.upload_file(path, BUCKET, key)

        os.remove(path)

        print(f"wrote {len(rows)} events to s3://{BUCKET}/{key}")

    consumer.commit()


batch, last_flush = [], time.time()

print("Listening for changes... press Ctrl+C to stop")

try:

    while True:

        msg = consumer.poll(1.0)

        if msg is not None:

            if msg.error():

                print("error:", msg.error())

            elif msg.value() is not None:

                data = json.loads(msg.value())

                p = data.get("payload", data)

                ts = p["ts_ms"]

                date = datetime.fromtimestamp(ts / 1000, timezone.utc).strftime("%Y-%m-%d")

                row = {

                    "op": p["op"],

                    "ts_ms": ts,

                    "before": json.dumps(p.get("before")),

                    "after": json.dumps(p.get("after")),

                }

                batch.append((p["source"]["table"], date, row))

        if batch and (len(batch) >= BATCH_SIZE or time.time() - last_flush >= BATCH_SECONDS):

            flush(batch)

            batch, last_flush = [], time.time()

except KeyboardInterrupt:

    pass

finally:

    if batch:

        flush(batch)

    consumer.close()

