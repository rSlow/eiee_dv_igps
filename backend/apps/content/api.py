from typing import Annotated

from django.shortcuts import get_object_or_404
from ninja import FilterLookup, FilterSchema, Query, Router
from ninja.pagination import PageNumberPagination, paginate

from .models import Article
from .schemas import ArticleDetailSchema, ArticleListSchema

router = Router(tags=["content"])


class ArticleFilter(FilterSchema):
    q: Annotated[str | None, FilterLookup(["title__icontains", "content__icontains"])] = None


@router.get("/articles/", response=list[ArticleListSchema])
@paginate(PageNumberPagination, page_size=20)
def list_articles(request, filters: Query[ArticleFilter]):
    queryset = Article.objects.filter(is_published=True)
    return filters.filter(queryset)


@router.get("/articles/{slug}/", response=ArticleDetailSchema)
def get_article(request, slug: str):
    # Http404 ninja сам превращает в 404 {"detail": ...}
    return get_object_or_404(Article, slug=slug, is_published=True)
