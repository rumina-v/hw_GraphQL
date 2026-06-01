from typing import Any

import strawberry
from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from graphql import GraphQLError
from strawberry.fastapi import BaseContext
from strawberry.permission import BasePermission
from strawberry.types import Info

from app.articles import (
    Article,
    create_article,
    delete_article,
    get_article,
    list_articles,
    update_article,
)
from app.auth import User, decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)


class GraphQLContext(BaseContext):
    def __init__(self, current_user: User | None):
        self.current_user = current_user


async def get_context(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> GraphQLContext:
    current_user = decode_access_token(credentials.credentials) if credentials else None
    return GraphQLContext(current_user=current_user)


class IsAuthenticated(BasePermission):
    message = "Authentication required: provide a valid Bearer access token"

    def has_permission(self, source: Any, info: Info, **kwargs: Any) -> bool:
        return info.context.current_user is not None


class CanReadArticles(IsAuthenticated):
    message = "Missing permission: articles:read"

    def has_permission(self, source: Any, info: Info, **kwargs: Any) -> bool:
        user = info.context.current_user
        return user is not None and "articles:read" in user.permissions


class CanWriteArticles(IsAuthenticated):
    message = "Missing permission: articles:write"

    def has_permission(self, source: Any, info: Info, **kwargs: Any) -> bool:
        user = info.context.current_user
        return user is not None and "articles:write" in user.permissions


@strawberry.type
class ArticleType:
    id: int
    title: str
    content: str


@strawberry.input
class ArticleInput:
    title: str
    content: str


def to_graphql(article: Article) -> ArticleType:
    return ArticleType(id=article.id, title=article.title, content=article.content)


@strawberry.type
class Query:
    @strawberry.field(permission_classes=[CanReadArticles])
    def articles(self) -> list[ArticleType]:
        return [to_graphql(article) for article in list_articles()]

    @strawberry.field(permission_classes=[CanReadArticles])
    def article(self, article_id: int) -> ArticleType | None:
        article = get_article(article_id)
        return to_graphql(article) if article else None


@strawberry.type
class Mutation:
    @strawberry.mutation(permission_classes=[CanWriteArticles])
    def create_article(self, article: ArticleInput) -> ArticleType:
        if not article.title.strip() or not article.content.strip():
            raise GraphQLError("Title and content must not be empty")

        created = create_article(title=article.title.strip(), content=article.content.strip())
        return to_graphql(created)

    @strawberry.mutation(permission_classes=[CanWriteArticles])
    def update_article(self, article_id: int, article: ArticleInput) -> ArticleType:
        if not article.title.strip() or not article.content.strip():
            raise GraphQLError("Title and content must not be empty")

        updated = update_article(
            article_id=article_id,
            title=article.title.strip(),
            content=article.content.strip(),
        )
        if updated is None:
            raise GraphQLError("Article not found")
        return to_graphql(updated)

    @strawberry.mutation(permission_classes=[CanWriteArticles])
    def delete_article(self, article_id: int) -> bool:
        if not delete_article(article_id):
            raise GraphQLError("Article not found")
        return True


schema = strawberry.Schema(query=Query, mutation=Mutation)
