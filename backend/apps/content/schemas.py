from ninja import ModelSchema

from .models import Article


class ArticleListSchema(ModelSchema):
    """Краткое представление статьи — для таблиц и списков."""

    class Meta:
        model = Article
        fields = ("id", "title", "slug", "is_published", "created_at", "updated_at")


class ArticleDetailSchema(ModelSchema):
    """Полное представление статьи вместе с HTML-содержимым."""

    class Meta:
        model = Article
        fields = (
            "id",
            "title",
            "slug",
            "content",
            "is_published",
            "created_at",
            "updated_at",
        )
