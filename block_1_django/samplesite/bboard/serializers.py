"""Сериализаторы DRF для моделей bboard (глава 30 учебника)."""
from rest_framework import serializers

from .models import Bb, Rubric


class RubricSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rubric
        fields = ("id", "name")


class BbSerializer(serializers.ModelSerializer):
    rubric_name = serializers.CharField(source="rubric.name", read_only=True)
    kind_display = serializers.CharField(source="get_kind_display", read_only=True)

    class Meta:
        model = Bb
        fields = (
            "id",
            "title",
            "content",
            "price",
            "published",
            "rubric",
            "rubric_name",
            "kind",
            "kind_display",
        )
        read_only_fields = ("published",)
