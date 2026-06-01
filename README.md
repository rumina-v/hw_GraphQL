# GraphQL Articles Homework

Самостоятельный FastAPI-проект с GraphQL CRUD для сущности `Article`.

## Реализовано

- GraphQL endpoint `/graphql` через Strawberry `GraphQLRouter`;
- SQLite-хранилище статей;
- CRUD: получение списка, получение одной статьи, создание, изменение и удаление;
- выдача JWT access-токена через `/auth/token`;
- проверка Bearer access-токена для GraphQL-запросов;
- permissions `articles:read` и `articles:write`;
- тесты авторизации, permissions и полного CRUD.

## Установка

```powershell
cd C:\Users\vikto\OneDrive\Desktop\hw_GraphQL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Запуск

```powershell
uvicorn app.main:app --reload
```

GraphQL IDE доступна по адресу `http://127.0.0.1:8000/graphql`.

## Получение токена

Пользователь с правами чтения и записи:

```powershell
curl.exe -X POST http://127.0.0.1:8000/auth/token `
  -H "Content-Type: application/x-www-form-urlencoded" `
  -d "username=editor&password=editor-password"
```

Пользователь только для чтения:

```text
username=reader
password=reader-password
```

Для GraphQL-запросов добавьте HTTP-заголовок:

```text
Authorization: Bearer <access_token>
```

## Примеры GraphQL

Получить список:

```graphql
query {
  articles {
    id
    title
    content
  }
}
```

Создать статью:

```graphql
mutation {
  createArticle(article: { title: "GraphQL", content: "FastAPI + Strawberry" }) {
    id
    title
    content
  }
}
```

Изменить статью:

```graphql
mutation {
  updateArticle(
    articleId: 1
    article: { title: "Updated", content: "New text" }
  ) {
    id
    title
    content
  }
}
```

Удалить статью:

```graphql
mutation {
  deleteArticle(articleId: 1)
}
```

## Проверка

```powershell
pytest
```
