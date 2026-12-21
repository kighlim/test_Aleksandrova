# -*- coding: utf-8 -*-
"""Наполнение БД учебными данными: суперпользователь admin/admin123, рубрики, объявления.

Запуск из папки samplesite:
    python manage.py seed_demo
Команда идемпотентна: повторный запуск не создаёт дублей.
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from bboard.models import Bb, Rubric

RUBRICS = ["Электроника", "Транспорт", "Книги и обучение", "Дом и мебель"]

BBS = [
    dict(title="Ноутбук Lenovo IdeaPad 5", rubric="Электроника", kind=Bb.Kinds.SELL,
         price="54990.00",
         content="16 ГБ ОЗУ, SSD 512 ГБ, диагональ 15.6 дюйма. Состояние отличное, гарантия ещё действует."),
    dict(title="iPhone 13 128 ГБ", rubric="Электроника", kind=Bb.Kinds.SELL,
         price="42000.00",
         content="Цвет Midnight, ёмкость аккумулятора 91%, полный комплект, чек сохранён."),
    dict(title="Горный велосипед Stels Navigator", rubric="Транспорт", kind=Bb.Kinds.SELL,
         price="18500.00",
         content="Рама 19 дюймов, 21 скорость, дисковые тормоза, недавно сделан ТО."),
    dict(title="Куплю детское автокресло", rubric="Транспорт", kind=Bb.Kinds.BUY,
         price="5000.00",
         content="Нужно кресло категории 9–36 кг, можно б/у в хорошем состоянии."),
    dict(title="Учебник Django 5 в примерах", rubric="Книги и обучение", kind=Bb.Kinds.EXCHANGE,
         price=None,
         content="Поменяю на книгу по PostgreSQL или отдам за шоколадку."),
    dict(title="Диван-кровать IKEA", rubric="Дом и мебель", kind=Bb.Kinds.RENT,
         price="1500.00",
         content="Сдам на месяц, раскладывается, вмещает двух человек."),
]


class Command(BaseCommand):
    help = "Создаёт суперпользователя admin/admin123, рубрики и тестовые объявления"

    def handle(self, *args, **options):
        User = get_user_model()
        user, created = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@example.com", "is_staff": True, "is_superuser": True},
        )
        if created or not user.check_password("admin123"):
            user.set_password("admin123")
            user.is_staff = True
            user.is_superuser = True
            user.save()
        self.stdout.write(f"Суперпользователь admin: {'создан' if created else 'обновлён'}")

        rubrics = {}
        for name in RUBRICS:
            rubric, _ = Rubric.objects.get_or_create(name=name)
            rubrics[name] = rubric
        self.stdout.write(f"Рубрик: {Rubric.objects.count()}")

        for item in BBS:
            rubric = rubrics[item["rubric"]]
            Bb.objects.update_or_create(
                title=item["title"],
                defaults=dict(
                    rubric=rubric,
                    kind=item["kind"],
                    price=item["price"],
                    content=item["content"],
                ),
            )
        self.stdout.write(f"Объявлений: {Bb.objects.count()}")
        self.stdout.write(self.style.SUCCESS("Демо-данные готовы."))
