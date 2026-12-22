import os
from contextlib import asynccontextmanager
from pathlib import Path

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/books")


def query(sql, params=()):
    # one connection and one transaction per query
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return conn.execute(sql, params).fetchall()


@asynccontextmanager
async def lifespan(app):
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(Path(__file__).with_name("schema.sql").read_text())
    yield


app = FastAPI(title="Book Neighbor", lifespan=lifespan)


class UserIn(BaseModel):
    username: str = Field(min_length=1)
    district: str = Field(min_length=1)


class BookIn(BaseModel):
    user_id: int
    title: str = Field(min_length=1)
    author: str = Field(min_length=1)


class Availability(BaseModel):
    is_available: bool


@app.post("/users", status_code=201)
def create_user(user: UserIn):
    try:
        return query("INSERT INTO users (username, district) VALUES (%s, %s) RETURNING *",
                     (user.username, user.district))[0]
    except psycopg.errors.UniqueViolation:
        raise HTTPException(409, "Username already taken")


@app.post("/books", status_code=201)
def create_book(book: BookIn):
    try:
        return query("INSERT INTO books (user_id, title, author) VALUES (%s, %s, %s) RETURNING *",
                     (book.user_id, book.title, book.author))[0]
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(404, "User not found")


@app.get("/books")
def list_available(district: str | None = None):
    return query("""SELECT b.id, b.title, b.author, u.username, u.district
                    FROM books b JOIN users u ON u.id = b.user_id
                    WHERE b.is_available AND (%s::text IS NULL OR u.district = %s)
                    ORDER BY b.id""", (district, district))


@app.patch("/books/{book_id}")
def set_availability(book_id: int, body: Availability):
    rows = query("UPDATE books SET is_available = %s WHERE id = %s RETURNING *",
                 (body.is_available, book_id))
    if not rows:
        raise HTTPException(404, "Book not found")
    return rows[0]


@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int):
    if not query("DELETE FROM books WHERE id = %s RETURNING id", (book_id,)):
        raise HTTPException(404, "Book not found")
