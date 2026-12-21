# -*- coding: utf-8 -*-
"""Приложение для демонстрации одиночного контейнера Docker.

Запрашивает имя и фамилию, сохраняет приветствие в /app/result/hello.txt.
При запуске с томом ./result:/app/result файл появится на хосте.
"""
import os

# Запрашиваем имя и фамилию
first_name = input("Введите ваше имя: ")
last_name = input("Введите вашу фамилию: ")

# Создаем приветственное сообщение
hello = (
    f"{first_name} {last_name}, "
    "приветствуем Вас на курсе 'Data Engineer с нуля до junior!'"
)

# Создаем папку результата, если ее нет (например, без подключенного тома)
os.makedirs("/app/result", exist_ok=True)

# Сохраняем сообщение в файл
with open("/app/result/hello.txt", "a", encoding="utf-8") as file:
    file.write(hello + "\n")

print("Сообщение для Вас сохранено в /app/result/hello.txt")
