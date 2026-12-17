import nh3
from django.db import models
from django.utils.text import slugify
from django_ckeditor_5.fields import CKEditor5Field

# Теги и атрибуты, которые разрешено оставлять в HTML из редактора.
# Всё остальное (в т.ч. <script>, on* атрибуты) вырезается.
ALLOWED_TAGS = {
    "p", "br", "hr", "span", "div",
    "h1", "h2", "h3", "h4", "h5", "h6",
    "strong", "b", "em", "i", "u", "s", "strike", "sub", "sup", "mark",
    "ul", "ol", "li",
    "blockquote", "pre", "code",
    "a", "img", "figure", "figcaption",
    "table", "thead", "tbody", "tfoot", "tr", "th", "td", "caption",
}

ALLOWED_ATTRIBUTES = {
    # "rel" не указываем: nh3 управляет им сам через link_rel.
    "a": {"href", "title", "target"},
    "img": {"src", "alt", "title", "width", "height", "class"},
    "span": {"class", "style"},
    "div": {"class", "style"},
    "p": {"class", "style"},
    "td": {"colspan", "rowspan"},
    "th": {"colspan", "rowspan"},
    "*": {"class"},
}


class Article(models.Model):
    title = models.CharField("Заголовок", max_length=255)
    slug = models.SlugField("Слаг", max_length=255, unique=True, blank=True)
    content = CKEditor5Field("Содержимое", config_name="extends")
    is_published = models.BooleanField("Опубликовано", default=False)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Обновлено", auto_now=True)

    class Meta:
        verbose_name = "Статья"
        verbose_name_plural = "Статьи"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title, allow_unicode=True)[:255]
        # Санитизация HTML перед сохранением — защита от XSS.
        self.content = nh3.clean(
            self.content or "",
            tags=ALLOWED_TAGS,
            attributes=ALLOWED_ATTRIBUTES,
        )
        super().save(*args, **kwargs)
