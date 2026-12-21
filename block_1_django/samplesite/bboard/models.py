"""Модели приложения bboard (главы 2, 4 учебника)."""
from django.core import validators
from django.db import models
from django.urls import reverse


class Rubric(models.Model):
    """Рубрика объявления."""

    name = models.CharField(
        max_length=20,
        db_index=True,
        unique=True,
        verbose_name="Название",
    )

    class Meta:
        verbose_name = "Рубрика"
        verbose_name_plural = "Рубрики"
        ordering = ("name",)

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("rubric_bbs", kwargs={"rubric_id": self.pk})


class Bb(models.Model):
    """Объявление на доске."""

    class Kinds(models.TextChoices):
        BUY = "b", "Куплю"
        SELL = "s", "Продам"
        EXCHANGE = "e", "Обменяю"
        RENT = "r", "Сдам в аренду"

    title = models.CharField(
        max_length=50,
        verbose_name="Товар",
        validators=[
            validators.RegexValidator(
                regex=r"^.{4,}$",
                message="Название должно содержать минимум 4 символа",
            )
        ],
    )
    content = models.TextField(verbose_name="Описание", null=True, blank=True)
    price = models.DecimalField(
        verbose_name="Цена",
        max_digits=7,
        decimal_places=2,
        null=True,
        blank=True,
    )
    published = models.DateTimeField(
        verbose_name="Опубликовано",
        auto_now_add=True,
        db_index=True,
    )
    rubric = models.ForeignKey(
        Rubric,
        on_delete=models.PROTECT,
        verbose_name="Рубрика",
        related_name="entries",
    )
    kind = models.CharField(
        max_length=1,
        choices=Kinds.choices,
        default=Kinds.SELL,
        verbose_name="Тип объявления",
    )
    image = models.ImageField(
        upload_to="bboard/images/",
        verbose_name="Изображение",
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = "Объявление"
        verbose_name_plural = "Объявления"
        ordering = ("-published", "title")

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("detail", kwargs={"pk": self.pk})
