
from fastapi import FastAPI, HTTPException

from pydantic import BaseModel, Field

import psycopg2

DB = dict(host="localhost", port=5433, dbname="freshmart",

          user="postgres", password="postgres")

app = FastAPI(title="DataBridge Push Connector")


class Order(BaseModel):

    product: str = Field(min_length=1)

    quantity: int = Field(gt=0)

    price: float = Field(gt=0)


@app.get("/health")

def health():

    try:

        with psycopg2.connect(**DB) as conn:

            with conn.cursor() as cur:

                cur.execute("SELECT 1")

        return {"status": "ok"}

    except Exception as e:

        raise HTTPException(status_code=503, detail=str(e))


@app.post("/orders")

def create_order(order: Order):

    try:

        with psycopg2.connect(**DB) as conn:

            with conn.cursor() as cur:

                cur.execute(

                    "INSERT INTO orders (product, quantity, price) "

                    "VALUES (%s, %s, %s) RETURNING id",

                    (order.product, order.quantity, order.price),

                )

                new_id = cur.fetchone()[0]

        return {"id": new_id, "message": "order saved"}

    except Exception as e:

        raise HTTPException(status_code=500, detail=str(e))

