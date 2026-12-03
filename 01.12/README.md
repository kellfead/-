# Выполнение заданий на языке Python

## Структура архива
- `task1_json/students.json` — исходный JSON-файл с данными о 5 студентах (ID, Ф. И. О., возраст, группа, средний балл).
- `task1_json/task1_students.py` — чтение JSON, вывод всех студентов, фильтрация старше 18 лет, поиск максимального среднего балла, добавление нового студента и сохранение в JSON.
- `task2_xml/books.xml` — XML-файл с 5 книгами (`id` в атрибуте `<book id="...">`, а также `title`, `author`, `year`, `price`).
- `task2_xml/task2_books.py` — работа через `lxml`: вывод названий всех книг, поиск книг дороже 1000 рублей, поиск по `id`, добавление новой книги и сохранение изменений.
- `task3_json_to_xml/products.json` — исходный JSON-файл с товарами (`id`, `name`, `price`, `category`).
- `task3_json_to_xml/json_to_xml.py` — конвертация товаров из `products.json` в `products.xml`.
- `task4_flask_app/` — мини-API на Flask (`/`, `/api/students`, `/api/students/<int:id>`, `/api/students/adults`) + фронтенд (`templates/index.html`, `static/style.css`, `static/app.js`).

## Установка зависимостей и запуск
```bash
pip install -r requirements.txt

# Задание 1
python task1_json/task1_students.py

# Задание 2
python task2_xml/task2_books.py

# Задание 3
python task3_json_to_xml/json_to_xml.py

# Задание 4 (запуск сервера на http://127.0.0.1:5000)
python task4_flask_app/app.py
```
