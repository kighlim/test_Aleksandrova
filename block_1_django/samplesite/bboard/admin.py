"""Настройки админки bboard (глава 2 и глава 7 учебника)."""
from django.contrib import admin

from .models import Bb, Rubric

admin.site.site_header = "Администрирование доски объявлений"
admin.site.site_title = "Доска объявлений"
admin.site.index_title = "Управление данными bboard"


@admin.register(Rubric)
class RubricAdmin(admin.ModelAdmin):
    list_display = ("name",)
    list_display_links = ("name",)
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Bb)
class BbAdmin(admin.ModelAdmin):
    list_display = ("rubric", "title", "kind", "price", "published")
    list_display_links = ("title", "rubric")
    list_filter = ("rubric", "kind", "published")
    search_fields = ("title", "content")
    list_editable = ("price",)
    ordering = ("-published",)
    date_hierarchy = "published"
    fields = ("title", "content", "price", "rubric", "kind", "image")
