from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.db import DB_PATH
from app.main import app


@pytest.fixture(autouse=True)
def clean_database() -> None:
    Path(DB_PATH).unlink(missing_ok=True)


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


def get_token(client: TestClient, username: str, password: str) -> str:
    response = client.post(
        "/auth/token",
        data={"username": username, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def graphql(client: TestClient, query: str, token: str | None = None) -> dict:
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    response = client.post("/graphql", json={"query": query}, headers=headers)
    assert response.status_code == 200
    return response.json()


def test_articles_query_requires_access_token(client: TestClient) -> None:
    payload = graphql(client, "{ articles { id title content } }")

    assert payload["data"] is None
    assert "Missing permission: articles:read" in payload["errors"][0]["message"]


def test_reader_can_query_but_cannot_create_article(client: TestClient) -> None:
    token = get_token(client, "reader", "reader-password")

    articles = graphql(client, "{ articles { id title content } }", token)
    create = graphql(
        client,
        'mutation { createArticle(article: { title: "No", content: "Access" }) { id } }',
        token,
    )

    assert articles == {"data": {"articles": []}}
    assert create["data"] is None
    assert "Missing permission: articles:write" in create["errors"][0]["message"]


def test_editor_can_run_full_article_crud(client: TestClient) -> None:
    token = get_token(client, "editor", "editor-password")

    created = graphql(
        client,
        'mutation { createArticle(article: { title: "Draft", content: "Text" }) { id title content } }',
        token,
    )
    article_id = created["data"]["createArticle"]["id"]

    selected = graphql(
        client,
        f"{{ article(articleId: {article_id}) {{ id title content }} }}",
        token,
    )
    updated = graphql(
        client,
        f'mutation {{ updateArticle(articleId: {article_id}, article: {{ title: "Published", content: "Updated" }}) {{ id title content }} }}',
        token,
    )
    deleted = graphql(
        client,
        f"mutation {{ deleteArticle(articleId: {article_id}) }}",
        token,
    )
    articles = graphql(client, "{ articles { id } }", token)

    assert selected["data"]["article"]["title"] == "Draft"
    assert updated["data"]["updateArticle"]["title"] == "Published"
    assert deleted == {"data": {"deleteArticle": True}}
    assert articles == {"data": {"articles": []}}
