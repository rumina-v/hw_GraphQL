from dataclasses import dataclass

from app.db import get_connection


@dataclass(frozen=True)
class Article:
    id: int
    title: str
    content: str


def _to_article(row: object) -> Article:
    return Article(id=row["id"], title=row["title"], content=row["content"])


def list_articles() -> list[Article]:
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, content FROM articles ORDER BY id"
        ).fetchall()
    return [_to_article(row) for row in rows]


def get_article(article_id: int) -> Article | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, title, content FROM articles WHERE id = ?",
            (article_id,),
        ).fetchone()
    return _to_article(row) if row else None


def create_article(title: str, content: str) -> Article:
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO articles (title, content) VALUES (?, ?)",
            (title, content),
        )
        article_id = cursor.lastrowid
    return Article(id=article_id, title=title, content=content)


def update_article(article_id: int, title: str, content: str) -> Article | None:
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE articles SET title = ?, content = ? WHERE id = ?",
            (title, content, article_id),
        )
    if cursor.rowcount == 0:
        return None
    return Article(id=article_id, title=title, content=content)


def delete_article(article_id: int) -> bool:
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM articles WHERE id = ?", (article_id,))
    return cursor.rowcount > 0
