"""Формы приложения bboard (главы 13–14 учебника)."""
from django import forms
from django.forms import modelformset_factory

from .models import Bb, Rubric


class BbForm(forms.ModelForm):
    """Форма создания и редактирования объявления."""

    class Meta:
        model = Bb
        fields = ("title", "content", "price", "rubric", "kind", "image")
        labels = {
            "title": "Название товара",
            "content": "Описание",
            "price": "Цена, ₽",
            "rubric": "Рубрика",
            "kind": "Тип объявления",
            "image": "Изображение",
        }
        help_texts = {
            "rubric": "Выберите рубрику из списка",
            "price": "Можно оставить пустым, если цена договорная",
        }
        field_classes = {"price": forms.DecimalField}
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4, "cols": 40}),
            "rubric": forms.Select(attrs={"size": 6}),
        }
        error_messages = {
            "rubric": {"required": "Не выбрана рубрика"},
            "title": {"required": "Укажите название товара"},
        }


class RubricForm(forms.ModelForm):
    """Форма для рубрики (используется в наборе форм)."""

    class Meta:
        model = Rubric
        fields = ("name",)
        labels = {"name": "Название рубрики"}


# Глава 14: набор форм для массового редактирования рубрик
RubricFormSet = modelformset_factory(
    Rubric,
    form=RubricForm,
    extra=1,
    can_delete=True,
)
