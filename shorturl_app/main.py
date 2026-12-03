import os
import secrets
import sqlite3
import string

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl

app = FastAPI(title="Short URL Service")
DB_PATH = os.getenv("DB_PATH", "data/urls.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


with get_connection() as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            short_id TEXT PRIMARY KEY,
            full_url TEXT NOT NULL,
            clicks INTEGER NOT NULL DEFAULT 0
        )
    """)


class URLItem(BaseModel):
    url: HttpUrl


@app.post("/shorten", status_code=201)
def shorten_url(item: URLItem, request: Request):
    alphabet = string.ascii_letters + string.digits
    with get_connection() as connection:
        while True:
            short_id = "".join(secrets.choice(alphabet) for _ in range(6))
            if connection.execute("SELECT 1 FROM urls WHERE short_id = ?", (short_id,)).fetchone() is None:
                break
        connection.execute(
            "INSERT INTO urls (short_id, full_url) VALUES (?, ?)",
            (short_id, str(item.url)),
        )
    return {"short_id": short_id, "short_url": str(request.url_for("redirect_to_url", short_id=short_id))}


@app.get("/stats/{short_id}")
def get_stats(short_id: str):
    with get_connection() as connection:
        row = connection.execute("SELECT * FROM urls WHERE short_id = ?", (short_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Short URL not found")
    return {"short_id": row["short_id"], "url": row["full_url"], "clicks": row["clicks"]}


@app.get("/{short_id}")
def redirect_to_url(short_id: str):
    with get_connection() as connection:
        row = connection.execute("SELECT full_url FROM urls WHERE short_id = ?", (short_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Short URL not found")
        connection.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_id = ?", (short_id,))
    return RedirectResponse(row["full_url"])
