"""PostgreSQL inference logging. Drop this file next to your FastAPI main.py."""
import os
import time

import psycopg2

DATABASE_URL = os.getenv("DATABASE_URL")


def _connect():
    return psycopg2.connect(DATABASE_URL)


def init_db(retries: int = 10, delay: float = 2.0) -> None:
    for attempt in range(retries):
        try:
            with _connect() as conn, conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS inferences (
                        id SERIAL PRIMARY KEY,
                        sepal_length DOUBLE PRECISION NOT NULL,
                        sepal_width  DOUBLE PRECISION NOT NULL,
                        petal_length DOUBLE PRECISION NOT NULL,
                        petal_width  DOUBLE PRECISION NOT NULL,
                        prediction   TEXT NOT NULL,
                        created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
                    )
                    """
                )
            return
        except psycopg2.OperationalError:
            if attempt == retries - 1:
                raise
            time.sleep(delay)


def log_inference(sl: float, sw: float, pl: float, pw: float, prediction: str) -> None:
    try:
        with _connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO inferences (sepal_length, sepal_width, petal_length,"
                " petal_width, prediction) VALUES (%s, %s, %s, %s, %s)",
                (sl, sw, pl, pw, prediction),
            )
    except Exception as exc:  # never let logging break a prediction
        print(f"[db] failed to log inference: {exc}")
