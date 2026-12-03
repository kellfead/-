# Django-проект: Информационная система «Учёт студентов» (Вариант №2)

## Выполнение всех 10 требований задания
1. **Django-проект и отдельное приложение:** проект `config` и приложение `students_app`.
2. **Три взаимосвязанные модели:** `Specialty` (Специальности) ← `StudyGroup` (Группы) ← `Student` (Студенты).
3. **Миграции:** готовы к применению через `python manage.py makemigrations` и `python manage.py migrate`.
4. **Минимум 15 записей в основной таблице:** команда `python manage.py seed_data` заполняет 3 специальности, 4 учебные группы и **16 студентов**.
5. **CRUD-операции:** просмотр списка и карточки студента, создание, редактирование и удаление записей.
6. **Не менее 5 маршрутов:**
   - `/` — главная страница (сводка, статистика, топ студентов)
   - `/students/` — реестр студентов с поиском, фильтрацией и пагинацией
   - `/students/create/` — добавление студента
   - `/students/<int:pk>/` — детальная карточка студента
   - `/students/<int:pk>/edit/` — редактирование студента
   - `/students/<int:pk>/delete/` — удаление студента
   - `/groups/` — список учебных групп
   - `/accounts/login/`, `/accounts/logout/`, `/admin/`
7. **Наследование HTML-шаблонов:** базовый шаблон `base.html` и дочерние (`dashboard.html`, `student_list.html`, `student_detail.html`, `student_form.html`, `student_confirm_delete.html`, `group_list.html`, `login.html`).
8. **Поиск и фильтрация:** поиск по Ф. И. О., номеру студенческого билета и email; фильтрация по группе, специальности, статусу обучения, форме обучения (бюджет/договор) и возрасту (> 18 лет).
9. **Административная панель:** настроены `ModelAdmin`, `TabularInline`, `list_display`, `list_filter`, `search_fields`, `list_editable` в `students_app/admin.py`.
10. **Серверная проверка данных и прав доступа:**
    - Валидаторы на уровне моделей (`RegexValidator`, `MinValueValidator`, `MaxValueValidator`, метод `clean()`) и форм (`StudentForm`).
    - Разграничение прав через `LoginRequiredMixin` и `PermissionRequiredMixin` (`add_student`, `change_student`, `delete_student`).

## Быстрый запуск
```bash
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

После запуска откройте `http://127.0.0.1:8000/`.

## Тестовые учётные записи (создаются командой `seed_data`)
- `admin` / `admin12345` — суперпользователь (полный доступ + `/admin/`)
- `methodist` / `methodist123` — методист деканата (CRUD студентов без доступа к `/admin/`)
- `viewer` / `viewer123` — только просмотр (попытка создания/редактирования/удаления вернёт `403 Forbidden`)
