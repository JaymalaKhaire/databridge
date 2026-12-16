
import csv, time

import yaml

import psycopg2

DB = dict(host="localhost", port=5433, dbname="freshmart",

          user="postgres", password="postgres")


def load_csv(source):

    with open(source["path"]) as f:

        rows = list(csv.DictReader(f))

    with psycopg2.connect(**DB) as conn:

        with conn.cursor() as cur:

            for r in rows:

                cur.execute(

                    "INSERT INTO stock (product, quantity) VALUES (%s, %s) "

                    "ON CONFLICT (product) DO UPDATE "

                    "SET quantity = EXCLUDED.quantity "

                    "WHERE stock.quantity IS DISTINCT FROM EXCLUDED.quantity",

                    (r["product"], int(r["quantity"])),

                )

    print(f"[{source['name']}] processed {len(rows)} rows")


def main():

    with open("connectors/sources.yaml") as f:

        sources = yaml.safe_load(f)["sources"]

    source = sources[0]

    while True:

        try:

            load_csv(source)

        except Exception as e:

            print(f"[{source['name']}] error: {e}")

        time.sleep(source["interval_seconds"])


main()

