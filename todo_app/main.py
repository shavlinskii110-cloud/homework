import os
import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="ToDo Service")
DB_PATH = os.getenv("DB_PATH", "data/todo.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


with get_connection() as connection:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            completed INTEGER NOT NULL DEFAULT 0
        )
    """)


class ItemCreate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: str
    description: str | None = None
    completed: bool = False


def item_to_dict(row):
    return {"id": row["id"], "title": row["title"],
            "description": row["description"], "completed": bool(row["completed"])}


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, item.completed),
        )
        row = connection.execute("SELECT * FROM items WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return item_to_dict(row)


@app.get("/items")
def list_items():
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM items ORDER BY id").fetchall()
    return [item_to_dict(row) for row in rows]


@app.get("/items/{item_id}")
def get_item(item_id: int):
    with get_connection() as connection:
        row = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item_to_dict(row)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE items SET title = ?, description = ?, completed = ? WHERE id = ?",
            (item.title, item.description, item.completed, item_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")
        row = connection.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    return item_to_dict(row)


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Item not found")
    return {"message": "Item deleted"}
