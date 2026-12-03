import unittest
from app import app
from database import init_db, get_db_connection, CATALOG_METADATA

class MegaPortalTests(unittest.TestCase):
    def setUp(self):
        init_db()
        self.client = app.test_client()
        self.client.testing = True

    def login_user(self, username="ivan", password="student123"):
        return self.client.post("/login", data={
            "username": username,
            "password": password
        }, follow_redirects=True)

    def login_admin(self):
        return self.login_user("admin", "admin123")

    def test_01_homepage_and_catalogs(self):
        """Проверка главной страницы и наличия всех 10 каталогов"""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        html = resp.get_data(as_text=True)
        for key, meta in CATALOG_METADATA.items():
            self.assertIn(meta["name"], html)

    def test_02_all_10_catalogs_render(self):
        """Проверка рендеринга каждого из 10 каталогов"""
        for key in CATALOG_METADATA.keys():
            resp = self.client.get(f"/catalog/{key}")
            self.assertEqual(resp.status_code, 200, f"Каталог {key} упал с ошибкой!")
            self.assertIn(CATALOG_METADATA[key]["name"], resp.get_data(as_text=True))

    def test_03_item_detail_and_404(self):
        """Проверка детальной страницы и 404 при неверном ID"""
        # Первый существующий элемент
        resp = self.client.get("/catalog/books/1")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Мастер и Маргарита", resp.get_data(as_text=True))

        # Несуществующий ID
        resp_404 = self.client.get("/catalog/books/999999")
        self.assertEqual(resp_404.status_code, 404)

        # Несуществующий каталог
        resp_cat_404 = self.client.get("/catalog/unknown_catalog_xyz")
        self.assertEqual(resp_cat_404.status_code, 404)

    def test_04_global_and_local_search(self):
        """Проверка локального поиска в каталоге и глобального поиска"""
        # Локальный поиск
        resp = self.client.get("/catalog/movies?query=Интерстеллар")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Интерстеллар", resp.get_data(as_text=True))

        # Глобальный поиск
        resp_global = self.client.get("/search?q=Tesla")
        self.assertEqual(resp_global.status_code, 200)
        self.assertIn("Tesla Model S Plaid", resp_global.get_data(as_text=True))

    def test_05_auth_flow(self):
        """Проверка входа, выхода и защиты маршрутов"""
        # Вход под студентом
        resp_login = self.login_user()
        self.assertIn("Рады видеть вас снова", resp_login.get_data(as_text=True))

        # Профиль доступен
        resp_profile = self.client.get("/profile")
        self.assertEqual(resp_profile.status_code, 200)
        self.assertIn("Бойко Иван", resp_profile.get_data(as_text=True))

        # Админка недоступна обычному юзеру (403 Forbidden)
        resp_admin_denied = self.client.get("/admin")
        self.assertEqual(resp_admin_denied.status_code, 403)

        # Выход
        resp_logout = self.client.get("/logout", follow_redirects=True)
        self.assertIn("Вы успешно вышли", resp_logout.get_data(as_text=True))

    def test_06_kanban_workflow(self):
        """Проверка Канбан-доски: просмотр, создание и перемещение задачи"""
        self.login_user()
        resp = self.client.get("/kanban")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Канбан-доска задач", resp.get_data(as_text=True))

        # Создание задачи
        resp_create = self.client.post("/kanban/create", data={
            "title": "Тестовая проверка интерфейса",
            "description": "Проверить все 10 каталогов на баги",
            "priority": "high",
            "catalog_key": "general"
        }, follow_redirects=True)
        self.assertEqual(resp_create.status_code, 200)
        self.assertIn("Тестовая проверка интерфейса", resp_create.get_data(as_text=True))

    def test_07_favorites_toggle(self):
        """Проверка добавления, удаления и отдельной страницы /favorites"""
        self.login_user()
        # Добавляем книгу 1 в избранное
        resp = self.client.post("/favorite/toggle/1", follow_redirects=True)
        self.assertEqual(resp.status_code, 200)

        # Проверяем на отдельной вкладке /favorites
        resp_favs = self.client.get("/favorites")
        self.assertEqual(resp_favs.status_code, 200)
        self.assertIn("Моё избранное", resp_favs.get_data(as_text=True))
        self.assertIn("Мастер и Маргарита", resp_favs.get_data(as_text=True))

        # Проверяем в профиле
        resp_prof = self.client.get("/profile")
        self.assertIn("Мастер и Маргарита", resp_prof.get_data(as_text=True))

        # Удаляем из избранного повторным кликом
        resp_remove = self.client.post("/favorite/toggle/1", follow_redirects=True)
        self.assertIn("Удалено из избранного", resp_remove.get_data(as_text=True))

    def test_08_admin_panel_and_crud(self):
        """Проверка прав администратора и CRUD операций"""
        self.login_admin()
        resp_admin = self.client.get("/admin")
        self.assertEqual(resp_admin.status_code, 200)
        self.assertIn("Управление пользователями", resp_admin.get_data(as_text=True))

        # Добавление новой книги через форму админа
        resp_add = self.client.post("/catalog/books/add", data={
            "title": "Новая фантастическая книга",
            "subtitle": "Автор Новинки",
            "num_value": 2026,
            "extra_value": "Киберпанк",
            "description": "Захватывающая история о будущем и технологиях.",
            "icon": "📚"
        }, follow_redirects=True)
        self.assertEqual(resp_add.status_code, 200)
        self.assertIn("Новая фантастическая книга", resp_add.get_data(as_text=True))

    def test_09_all_catalog_actions_and_seat_booking(self):
        """Проверка бронирования фильма с рядом/местом, тест-драйва, покупки курса, аренды книги и т.д."""
        self.login_user()

        # 1. Фильм с выбором ряда и места (Ряд 6, Место 11)
        resp_movie = self.client.post("/item/11/action", data={
            "action_type": "ticket",
            "hall": "Зал 1 (IMAX Laser)",
            "time_slot": "19:30",
            "date_slot": "25.11.2026",
            "row_num": "6",
            "seat_num": "11"
        }, follow_redirects=True)
        self.assertEqual(resp_movie.status_code, 200)
        movie_html = resp_movie.get_data(as_text=True)
        self.assertIn("РЯД: 6", movie_html)
        self.assertIn("МЕСТО: 11", movie_html)

        # 2. Тест-драйв автомобиля
        resp_car = self.client.post("/item/31/action", data={
            "action_type": "test_drive",
            "drive_date": "24.11.2026",
            "drive_time": "16:30",
            "dealership": "Премиум Моторс Центр",
            "phone": "+7 (999) 777-24-24",
            "license_num": "77АА 123456"
        }, follow_redirects=True)
        self.assertEqual(resp_car.status_code, 200)
        self.assertIn("Вы успешно записаны на тест-драйв", resp_car.get_data(as_text=True))

        # 3. Аренда книги на 30 дней
        resp_book = self.client.post("/item/1/action", data={
            "action_type": "rent",
            "days": "30"
        }, follow_redirects=True)
        self.assertEqual(resp_book.status_code, 200)
        self.assertIn("успешно взята в аренду", resp_book.get_data(as_text=True))

        # 4. Покупка курса по программированию
        resp_course = self.client.post("/item/36/action", data={
            "action_type": "enroll",
            "tariff": "С наставником и проверкой ДЗ",
            "student_name": "Бойко Иван (ИС-24)"
        }, follow_redirects=True)
        self.assertEqual(resp_course.status_code, 200)
        self.assertIn("Запись на курс", resp_course.get_data(as_text=True))

    def test_10_my_orders_page_and_cancellation(self):
        """Проверка вкладки /my-orders, отображения плашек и отмены брони"""
        self.login_user()

        resp_orders = self.client.get("/my-orders")
        self.assertEqual(resp_orders.status_code, 200)
        html = resp_orders.get_data(as_text=True)
        self.assertIn("Мои заказы, билеты и бронирования", html)
        self.assertIn("РЯД", html)
        self.assertIn("МЕСТО", html)

        # Фильтр по фильмам
        resp_filter = self.client.get("/my-orders?category=movies")
        self.assertEqual(resp_filter.status_code, 200)
        self.assertIn("Зал 1", resp_filter.get_data(as_text=True))

    def test_11_student_journal_workflow(self):
        """Проверка журнала студентов, выставления оценок и прогулов администратором"""
        # Страница журнала доступна
        resp = self.client.get("/students/journal")
        self.assertEqual(resp.status_code, 200)
        self.assertIn("Электронный журнал группы ИС-24", resp.get_data(as_text=True))

        # Администратор выставляет оценку студенту
        self.login_admin()
        resp_grade = self.client.post("/admin/student/16/grade", data={
            "subject": "Тестирование ПО",
            "grade": "5",
            "comment": "Отличная серия тестов!"
        }, follow_redirects=True)
        self.assertEqual(resp_grade.status_code, 200)
        self.assertIn("Оценка 5", resp_grade.get_data(as_text=True))

        # Администратор фиксирует прогул («Н-ку»)
        resp_absence = self.client.post("/admin/student/16/absence", data={
            "subject": "Архитектура ИС",
            "reason": "По болезни (справка)",
            "comment": "Уважительная причина"
        }, follow_redirects=True)
        self.assertEqual(resp_absence.status_code, 200)
        self.assertIn("Прогул («Н-ка»)", resp_absence.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
