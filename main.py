from contextlib import contextmanager
import os
import sqlite3
from pathlib import Path
from typing import Generator

import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Product Store", description="Product CRUD API with a web UI")

VOLUME_PATH = os.environ.get("RAILWAY_VOLUME_MOUNT_PATH")
DATABASE_URL = os.environ.get("DATABASE_URL")
if os.environ.get("VERCEL") == "1" and not DATABASE_URL:
    raise RuntimeError("Set DATABASE_URL to a persistent PostgreSQL database on Vercel")

DATABASE_PATH = (
    Path(VOLUME_PATH) / "products.db"
    if VOLUME_PATH
    else Path(__file__).with_name("products.db")
)
UI_PATH = Path(__file__).parent / "static" / "index.html"


class ProductCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    price: float = Field(gt=0)
    stock: int = Field(default=0, ge=0)


class Product(ProductCreate):
    id: int


@contextmanager
def get_connection() -> Generator[
    sqlite3.Connection | psycopg.Connection, None, None
]:
    if DATABASE_URL:
        connection = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    else:
        connection = sqlite3.connect(DATABASE_PATH)
        connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def _execute(
    connection: sqlite3.Connection | psycopg.Connection,
    query: str,
    parameters: tuple[object, ...] = (),
) -> sqlite3.Cursor | psycopg.Cursor:
    if DATABASE_URL:
        query = query.replace("?", "%s")
    return connection.execute(query, parameters)


def initialize_database() -> None:
    with get_connection() as connection:
        id_column = (
            "BIGSERIAL PRIMARY KEY"
            if DATABASE_URL
            else "INTEGER PRIMARY KEY AUTOINCREMENT"
        )
        _execute(
            connection,
            f"""
            CREATE TABLE IF NOT EXISTS products (
                id {id_column},
                name TEXT NOT NULL,
                description TEXT,
                price DOUBLE PRECISION NOT NULL CHECK (price > 0),
                stock INTEGER NOT NULL CHECK (stock >= 0)
            )
            """
        )


initialize_database()


@app.get("/", include_in_schema=False)
def home() -> FileResponse:
    return FileResponse(UI_PATH)


@app.post(
    "/products/",
    response_model=Product,
    status_code=status.HTTP_201_CREATED,
)
def create_product(product_data: ProductCreate) -> Product:
    with get_connection() as connection:
        insert_query = """
            INSERT INTO products (name, description, price, stock)
            VALUES (?, ?, ?, ?)
        """
        if DATABASE_URL:
            insert_query += " RETURNING id"
        cursor = _execute(
            connection,
            insert_query,
            (
                product_data.name,
                product_data.description,
                product_data.price,
                product_data.stock,
            ),
        )
        if DATABASE_URL:
            created_row = cursor.fetchone()
            product_id = created_row["id"] if created_row else None
        else:
            product_id = cursor.lastrowid
        if product_id is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Could not determine the created product ID",
            )
        row = _execute(
            connection, "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not load the created product",
        )
    return Product(**dict(row))


@app.get("/products/", response_model=list[Product])
def get_products() -> list[Product]:
    with get_connection() as connection:
        rows = _execute(
            connection, "SELECT * FROM products ORDER BY id DESC"
        ).fetchall()
    return [Product(**dict(row)) for row in rows]


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int) -> Product:
    with get_connection() as connection:
        row = _execute(
            connection, "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return Product(**dict(row))


@app.put("/products/{product_id}", response_model=Product)
def update_product(product_id: int, product_data: ProductCreate) -> Product:
    with get_connection() as connection:
        cursor = _execute(
            connection,
            """
            UPDATE products
            SET name = ?, description = ?, price = ?, stock = ?
            WHERE id = ?
            """,
            (
                product_data.name,
                product_data.description,
                product_data.price,
                product_data.stock,
                product_id,
            ),
        )
        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found",
            )
        row = _execute(
            connection, "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    if row is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return Product(**dict(row))


@app.delete("/products/{product_id}")
def delete_product(product_id: int) -> dict[str, str]:
    with get_connection() as connection:
        cursor = _execute(
            connection, "DELETE FROM products WHERE id = ?", (product_id,)
        )
    if cursor.rowcount == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found",
        )
    return {"message": "Product deleted successfully"}
