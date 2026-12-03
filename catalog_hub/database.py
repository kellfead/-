import sqlite3
import os
import json
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "portal.db")

CATALOG_METADATA = {
    "books": {
        "name": "Каталог книг",
        "description": "Классика, современная проза, фантастика и поэзия мировых авторов",
        "icon": "📚",
        "color": "#6366f1",
        "bg_soft": "#eef2ff",
        "fields": {
            "title": "Название книги",
            "subtitle": "Автор",
            "num_value": "Год издания",
            "extra_value": "Жанр"
        }
    },
    "shop": {
        "name": "Интернет-магазин",
        "description": "Электроника, уютные гаджеты, аксессуары и полезные товары",
        "icon": "🛍️",
        "color": "#ec4899",
        "bg_soft": "#fdf2f8",
        "fields": {
            "title": "Название товара",
            "subtitle": "Категория",
            "num_value": "Цена (руб.)",
            "extra_value": "Наличие на складе"
        }
    },
    "movies": {
        "name": "Каталог фильмов",
        "description": "Культовое кино, оскароносные шедевры, анимация и сериалы",
        "icon": "🎬",
        "color": "#f97316",
        "bg_soft": "#fff7ed",
        "fields": {
            "title": "Название фильма",
            "subtitle": "Жанр",
            "num_value": "Год выпуска",
            "extra_value": "Рейтинг IMDb"
        }
    },
    "students": {
        "name": "Учёт студентов",
        "description": "Электронный реестр учащихся, учебных групп и успеваемости",
        "icon": "🎓",
        "color": "#0ea5e9",
        "bg_soft": "#f0f9ff",
        "fields": {
            "title": "Ф. И. О. студента",
            "subtitle": "Учебная группа",
            "num_value": "Возраст",
            "extra_value": "Форма обучения"
        }
    },
    "games": {
        "name": "Каталог видеоигр",
        "description": "Популярные игры, классика геймдева и сетевые приключения",
        "icon": "🎮",
        "color": "#8b5cf6",
        "bg_soft": "#f5f3ff",
        "fields": {
            "title": "Название игры",
            "subtitle": "Жанр",
            "num_value": "Год релиза",
            "extra_value": "Игровая платформа"
        }
    },
    "travel": {
        "name": "Туристическое агентство",
        "description": "Горящие туры, горные экспедиции и пляжный отдых по всему миру",
        "icon": "✈️",
        "color": "#10b981",
        "bg_soft": "#ecfdf5",
        "fields": {
            "title": "Название тура",
            "subtitle": "Страна и курорт",
            "num_value": "Стоимость (руб.)",
            "extra_value": "Длительность (дней)"
        }
    },
    "cars": {
        "name": "Каталог автомобилей",
        "description": "Новые и проверенные автомобили, электрокары и спорткупе",
        "icon": "🚗",
        "color": "#ef4444",
        "bg_soft": "#fef2f2",
        "fields": {
            "title": "Марка и модель",
            "subtitle": "Тип кузова / привод",
            "num_value": "Цена (руб.)",
            "extra_value": "Год выпуска"
        }
    },
    "courses": {
        "name": "Учебные курсы",
        "description": "Онлайн-программы по веб-разработке, Data Science и дизайну",
        "icon": "💻",
        "color": "#14b8a6",
        "bg_soft": "#f0fdfa",
        "fields": {
            "title": "Название курса",
            "subtitle": "Ведущий преподаватель",
            "num_value": "Объём (ак. часов)",
            "extra_value": "Уровень сложности"
        }
    },
    "restaurant": {
        "name": "Меню ресторана",
        "description": "Авторские блюда от шефа, домашняя выпечка и кофейная карта",
        "icon": "🍲",
        "color": "#eab308",
        "bg_soft": "#fefce8",
        "fields": {
            "title": "Наименование блюда",
            "subtitle": "Категория кухни",
            "num_value": "Цена (руб.)",
            "extra_value": "Время подачи (мин)"
        }
    },
    "sports": {
        "name": "Спортивные команды",
        "description": "Профессиональные клубы, статистика сезонов и кубковые трофеи",
        "icon": "🏆",
        "color": "#d946ef",
        "bg_soft": "#fdf4ff",
        "fields": {
            "title": "Название клуба",
            "subtitle": "Город базирования",
            "num_value": "Количество побед",
            "extra_value": "Лига / Дивизион"
        }
    }
}

# Добавляем обложки для всех 10 каталогов
for key, meta in CATALOG_METADATA.items():
    meta["cover_image"] = f"/static/images/catalogs/{key}.jpg"


def get_item_image_url(catalog_key, title):
    safe_title = "".join(c for c in title if c.isalnum() or c in (" ", "_", "-")).rstrip()
    filename = f"{catalog_key}_{safe_title[:25].strip().replace(' ', '_')}.jpg"
    full_path = os.path.join(os.path.dirname(__file__), "static", "images", "items", filename)
    if os.path.exists(full_path):
        return f"/static/images/items/{filename}"
    cat_cover = os.path.join(os.path.dirname(__file__), "static", "images", "catalogs", f"{catalog_key}.jpg")
    if os.path.exists(cat_cover):
        return f"/static/images/catalogs/{catalog_key}.jpg"
    return "/static/images/catalogs/books.jpg"


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Таблица пользователей
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        full_name TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'user', -- 'admin' или 'user'
        is_active INTEGER NOT NULL DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Универсальная таблица сущностей 10 каталогов
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS catalog_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        catalog_key TEXT NOT NULL,
        title TEXT NOT NULL,
        subtitle TEXT NOT NULL,
        num_value REAL NOT NULL,
        extra_value TEXT NOT NULL,
        description TEXT NOT NULL,
        icon TEXT NOT NULL DEFAULT '✨',
        image_url TEXT NOT NULL DEFAULT '',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Проверяем наличие колонки image_url в catalog_items
    cursor.execute("PRAGMA table_info(catalog_items)")
    columns = [col[1] for col in cursor.fetchall()]
    if "image_url" not in columns:
        cursor.execute("ALTER TABLE catalog_items ADD COLUMN image_url TEXT NOT NULL DEFAULT ''")

    # Обновляем image_url для существующих записей если пусто
    cursor.execute("SELECT id, catalog_key, title, image_url FROM catalog_items")
    rows = cursor.fetchall()
    for row in rows:
        if not row["image_url"]:
            img = get_item_image_url(row["catalog_key"], row["title"])
            cursor.execute("UPDATE catalog_items SET image_url = ? WHERE id = ?", (img, row["id"]))
    conn.commit()

    # Таблица избранного
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS favorites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        item_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        UNIQUE(user_id, item_id),
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(item_id) REFERENCES catalog_items(id) ON DELETE CASCADE
    );
    """)

    # Таблица задач Канбан-доски
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS kanban_tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        status TEXT NOT NULL DEFAULT 'todo', -- 'todo', 'in_progress', 'review', 'done'
        priority TEXT NOT NULL DEFAULT 'medium', -- 'low', 'medium', 'high'
        catalog_key TEXT DEFAULT 'general',
        created_by_id INTEGER NOT NULL,
        assigned_to_id INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(created_by_id) REFERENCES users(id),
        FOREIGN KEY(assigned_to_id) REFERENCES users(id)
    );
    """)

    # Таблица заказов, покупок, бронирований, билетов и тест-драйвов
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        item_id INTEGER NOT NULL,
        catalog_key TEXT NOT NULL,
        order_type TEXT NOT NULL, 
        -- 'book_rent', 'book_buy', 'shop_buy', 'movie_ticket', 'test_drive', 
        -- 'course_enroll', 'tour_booking', 'game_buy', 'restaurant_order', 
        -- 'sport_ticket', 'sport_participant'
        title TEXT NOT NULL,
        details_json TEXT NOT NULL DEFAULT '{}',
        total_price REAL NOT NULL DEFAULT 0.0,
        status TEXT NOT NULL DEFAULT 'confirmed', -- 'confirmed', 'completed', 'cancelled'
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE,
        FOREIGN KEY(item_id) REFERENCES catalog_items(id) ON DELETE CASCADE
    );
    """)

    # Таблица электронного журнала успеваемости и посещаемости студентов
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS student_journal (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_item_id INTEGER NOT NULL,
        subject TEXT NOT NULL,
        grade INTEGER, -- 2, 3, 4, 5
        is_absence INTEGER DEFAULT 0, -- 1 = прогул / 'Н', 0 = оценка
        absence_reason TEXT DEFAULT '',
        comment TEXT DEFAULT '',
        recorded_by_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(student_item_id) REFERENCES catalog_items(id) ON DELETE CASCADE,
        FOREIGN KEY(recorded_by_id) REFERENCES users(id)
    );
    """)

    conn.commit()

    # Проверяем, нужно ли наполнить базу тестовыми пользователями и каталогами
    cursor.execute("SELECT COUNT(*) as count FROM users")
    if cursor.fetchone()["count"] == 0:
        seed_data(conn)

    # Проверяем, нужно ли добавить стартовые заказы и журнал успеваемости
    cursor.execute("SELECT COUNT(*) as count FROM orders")
    if cursor.fetchone()["count"] == 0:
        seed_orders_and_journal(conn)

    conn.close()


def seed_data(conn):
    cursor = conn.cursor()

    # Создаём 2 пользователей: Администратор и Студент Бойко Иван
    admin_pw = generate_password_hash("admin123")
    ivan_pw = generate_password_hash("student123")

    cursor.execute("""
    INSERT INTO users (username, email, password_hash, full_name, role)
    VALUES (?, ?, ?, ?, ?)
    """, ("admin", "admin@portal.local", admin_pw, "Администратор Системы", "admin"))

    cursor.execute("""
    INSERT INTO users (username, email, password_hash, full_name, role)
    VALUES (?, ?, ?, ?, ?)
    """, ("ivan", "ivan.boyko@is24.edu", ivan_pw, "Бойко Иван (ИС-24)", "user"))

    # Наполняем все 10 каталогов богатыми и интересными данными (по 5-6 позиций на каждый)
    items = [
        # 1. Книги
        ("books", "Мастер и Маргарита", "Михаил Булгаков", 1967, "Роман", "Мистический визит Воланда и его свиты в Москву, история Понтия Пилата и вечной любви.", "📖"),
        ("books", "Преступление и наказание", "Фёдор Достоевский", 1866, "Роман", "Глубокий психологический роман о границах дозволенного и искуплении вины.", "⚖️"),
        ("books", "1984", "Джордж Оруэлл", 1949, "Антиутопия", "Тотальный контроль, двоемыслие и сопротивление одного человека всесильному Большому Брату.", "👁️"),
        ("books", "Властелин колец", "Дж. Р. Р. Толкин", 1954, "Фэнтези", "Великая сага о дружбе, Братстве Кольца и спасении Средиземья от Тьмы.", "💍"),
        ("books", "451 градус по Фаренгейту", "Рэй Брэдбери", 1953, "Фантастика", "Мир, где книги запрещены законом, а пожарные бригады их безжалостно сжигают.", "🔥"),

        # 2. Интернет-магазин
        ("shop", "Ноутбук Pro Developer 16", "Ноутбуки", 149990, "В наличии (12 шт)", "Мощнейший портативный ноутбук на 16 ядер с 64 ГБ ОЗУ для компиляции и веб-разработки.", "💻"),
        ("shop", "Механическая клавиатура Pastel Fox", "Периферия", 8490, "В наличии (25 шт)", "Тихие смазанные свитчи, мягкая RGB-подсветка и уютный ретро-дизайн клавиш.", "⌨️"),
        ("shop", "Беспроводные наушники QuietSound", "Аудио", 19990, "В наличии (7 шт)", "Премиальное активное шумоподавление, 40 часов автономной работы и кристальный звук.", "🎧"),
        ("shop", "Эргономичное кресло Ergoflex", "Мебель", 28500, "Под заказ", "Дышащая сетка, регулируемая поясничная поддержка для долгих продуктивных сессий.", "🪑"),
        ("shop", "Смартфон Nova Ultra 5G", "Смартфоны", 79900, "В наличии (15 шт)", "OLED-экран 120 Гц, тройная камера студийного качества и быстрая зарядка 100 Вт.", "📱"),

        # 3. Фильмы
        ("movies", "Интерстеллар", "Научная фантастика", 2014, "8.7", "Эпическое путешествие сквозь червоточину в поисках нового дома для человечества.", "🚀"),
        ("movies", "Начало", "Триллер / Фантастика", 2010, "8.8", "Искусство кражи и внедрения секретов в подсознание человека во время сна.", "🌀"),
        ("movies", "Унесённые призраками", "Аниме / Сказка", 2001, "8.6", "Шедевр Хаяо Миядзаки о девочке Тихиро, попавшей в волшебный мир духов.", "⛩️"),
        ("movies", "Матрица", "Киберпанк", 1999, "8.7", "Хакер Нео узнаёт правду об иллюзорности мира и восстаёт против машинного разума.", "🕶️"),
        ("movies", "Темный рыцарь", "Боевик / Драма", 2008, "9.0", "Противостояние Бэтмена и анархического Джокера на улицах мрачного Готэма.", "🦇"),

        # 4. Студенты
        ("students", "Бойко Иван Александрович", "ИС-24", 19, "Бюджет", "Отличник, специалист по Flask, Python и разработке защищённых веб-систем.", "🦊"),
        ("students", "Алексеева Анна Сергеевна", "ИС-24", 18, "Бюджет", "Увлекается UI/UX-дизайном, версткой интерфейсов и доступностью для пользователей.", "🎨"),
        ("students", "Смирнов Дмитрий Павлович", "ИС-23", 20, "Договор", "Frontend-разработчик, активно изучает Vue.js и сборку сложных SPA-проектов.", "⚡"),
        ("students", "Ковалёва Екатерина Андреевна", "ИС-24", 19, "Бюджет", "Специализируется на реляционных базах данных, PostgreSQL и миграциях Alembic.", "📊"),
        ("students", "Михайлов Кирилл Игоревич", "ИС-22", 21, "Бюджет", "Староста потока, победитель олимпиад по системному администрированию.", "🏆"),

        # 5. Игры
        ("games", "Ведьмак 3: Дикая Охота", "RPG", 2015, "PC / Console", "Огромный живой открытый мир, глубокий сюжет и охота на чудовищ в роли Геральта.", "🐺"),
        ("games", "Cyberpunk 2077", "Action / RPG", 2020, "PC / PS5 / Xbox", "Неоновый мегаполис Найт-Сити, киберимпланты и борьба за выживание в теле наёмника V.", "🌆"),
        ("games", "Hollow Knight", "Метроидвания", 2017, "PC / Switch", "Атмосферное мрачное приключение маленького рыцаря в руинах королевства Халлоунест.", "🗡️"),
        ("games", "Baldur's Gate 3", "Пошаговая RPG", 2023, "PC / PS5", "Триумфальная ролевая игра с беспрецедентной свободой выбора и тактическими боями.", "🎲"),
        ("games", "Portal 2", "Головоломка", 2011, "PC", "Гениальные пространственные загадки с портальной пушкой под язвительные шутки GLaDOS.", "🧪"),

        # 6. Туры
        ("travel", "Северное сияние в Мурманске", "Россия, Мурманск", 42000, "4", "Охота за Авророй, катание на хаски, Териберка и свежие морепродукты Баренцева моря.", "❄️"),
        ("travel", "Цветение сакуры в Киото", "Япония, Киото", 225000, "10", "Древние храмы, бамбуковые рощи Арасиямы, чайные церемонии и весенний Киото.", "🌸"),
        ("travel", "Сокровища Каппадокии", "Турция, Гёреме", 68000, "6", "Полёт на воздушных шарах над долинами на рассвете, подземные города и пещерные отели.", "🎈"),
        ("travel", "Мальдивский релакс", "Мальдивы, Мале", 185000, "7", "Белоснежные пляжи, вилла над лазурным океаном, снорклинг со скатами и черепахами.", "🏝️"),
        ("travel", "Альпийские озёра Швейцарии", "Швейцария, Интерлакен", 195000, "8", "Панорамные поезда, горные вершины Юнгфрауйох и зеркальные бирюзовые озёра.", "🏔️"),

        # 7. Автомобили
        ("cars", "Porsche 911 Carrera S", "Купе / Задний", 18500000, "2024", "Культовый оппозитный 6-цилиндровый битурбо двигатель, разгон до 100 км/ч за 3.5 сек.", "🏎️"),
        ("cars", "BMW M5 Competition", "Седан / Полный", 14900000, "2023", "625 лошадиных сил, премиальный комфорт бизнес-класса и ураганная динамика трека.", "⚡"),
        ("cars", "Tesla Model S Plaid", "Электро / Полный", 11200000, "2024", "1020 л.с., разгон до сотни быстрее 2.1 секунды, автопилот и рекордный запас хода.", "🔋"),
        ("cars", "Toyota Land Cruiser 300", "Внедорожник / Полный", 12500000, "2023", "Легендарная надёжность, рамная конструкция и абсолютная уверенность на любом бездорожье.", "🚙"),
        ("cars", "Audi RS6 Avant", "Универсал / Полный", 16300000, "2024", "Идеальный баланс семейного универсала с мускулистым характером спорткара V8.", "🏁"),

        # 8. Курсы
        ("courses", "Python-разработчик: от нуля до Middle", "Алексей Соколов", 180, "Для начинающих", "Полный курс: синтаксис, ООП, базы данных, веб-фреймворки и командная разработка.", "🐍"),
        ("courses", "Backend на Flask и SQLAlchemy", "Филипп Веселов", 70, "Средний", "Проектирование чистой архитектуры, шаблоны Jinja2, ORM, REST API и безопасность.", "⚙️"),
        ("courses", "Современный Frontend на Vue 3", "Елена Морозова", 90, "Средний", "Реактивность, Composition API, Pinia, маршрутизация и адаптивный интерфейс.", "✨"),
        ("courses", "DevOps и развертывание: Docker, Nginx, CI/CD", "Михаил Григорьев", 64, "Продвинутый", "Контейнеризация, автоматизация деплоя, безопасность серверов и мониторинг.", "🐳"),
        ("courses", "UI/UX Дизайн мобильных и веб-систем", "Ксения Романова", 85, "Для начинающих", "Figma, дизайн-системы, проектирование пользовательских сценариев и прототипирование.", "🎨"),

        # 9. Меню ресторана
        ("restaurant", "Фирменный рамен с томлёной грудинкой", "Супы и горячее", 690, "15", "Наваристый бульон на фермерских костях, домашняя лапша, яйцо рамэн и древесные грибы.", "🍜"),
        ("restaurant", "Лосось на гриле со спаржей", "Рыба и морепродукты", 1150, "20", "Нежное филе лосося с соусом тар-тар, спаржей на углях и свежим лимоном.", "🐟"),
        ("restaurant", "Пицца Четыре сыра с трюфельным маслом", "Пицца", 780, "12", "Хрустящее тесто на живой закваске, моцарелла, горгонзола, пармезан и рикотта.", "🍕"),
        ("restaurant", "Фисташковый чизкейк «Сан-Себастьян»", "Десерты", 490, "5", "Нежнейший сливочный испанский чизкейк с карамельной корочкой и свежими ягодами.", "🍰"),
        ("restaurant", "Матча-латте на кокосовом молоке", "Напитки", 350, "4", "Премиальный японский церемониальный чай матча с кремовой кокосовой пенкой.", "🍵"),

        # 10. Спортивные команды
        ("sports", "ФК «Зенит»", "Санкт-Петербург", 28, "РПЛ", "Многократный чемпион России, лидер турнирной таблицы и обладатель национальных кубков.", "⚽"),
        ("sports", "ХК «СКА»", "Санкт-Петербург", 42, "КХЛ", "Один из сильнейших хоккейных клубов Континентальной лиги, двукратный обладатель Кубка Гагарина.", "🏒"),
        ("sports", "Team Spirit", "Международный состав", 35, "Киберспорт (Dota 2 / CS2)", "Двукратные чемпионы мира The International, легендарная киберспортивная организация.", "🐉"),
        ("sports", "ПБК «ЦСКА»", "Москва", 31, "Единая Лига ВТБ", "Флагман отечественного баскетбола с богатой историей европейских побед.", "🏀"),
        ("sports", "Red Bull Racing", "Милтон-Кинс", 21, "Формула-1", "Доминирующая команда автоспорта, обладатели кубка конструкторов и рекордных подиумов.", "🏎️")
    ]

    for item in items:
        img_url = get_item_image_url(item[0], item[1])
        cursor.execute("""
        INSERT INTO catalog_items (catalog_key, title, subtitle, num_value, extra_value, description, icon, image_url)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (*item, img_url))

    # Стартовые задачи на Канбан-доске
    tasks = [
        ("Обновить каталог книг", "Добавить романы братьев Стругацких и настроить фильтры жанров.", "done", "medium", "books", 1, 2),
        ("Подготовить отчёт по Лабораторной №1", "Собрать скриншоты 10 каталогов, маршруты и выводы для сдачи преподавателю.", "in_progress", "high", "general", 2, 2),
        ("Интегрировать корзину для интернет-магазина", "Реализовать расчет общей стоимости выбранных гаджетов.", "todo", "high", "shop", 1, 2),
        ("Проверить ведомость группы ИС-24", "Сверить список студентов и актуальные учебные данные.", "review", "low", "students", 1, 1),
        ("Добавить десерты в меню ресторана", "Внести новые авторские позиции и рассчитать калорийность.", "todo", "medium", "restaurant", 2, 2)
    ]

    for t in tasks:
        cursor.execute("""
        INSERT INTO kanban_tasks (title, description, status, priority, catalog_key, created_by_id, assigned_to_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, t)

    conn.commit()


def seed_orders_and_journal(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = 'ivan'")
    user = cursor.fetchone()
    if not user:
        return
    user_id = user["id"]

    cursor.execute("SELECT id, catalog_key, title, num_value FROM catalog_items")
    items_by_title = {row["title"]: row for row in cursor.fetchall()}

    # 1. Билет в кино с рядом и местом
    if "Интерстеллар" in items_by_title:
        it = items_by_title["Интерстеллар"]
        details = {
            "movie": "Интерстеллар",
            "hall": "Зал 1 (IMAX Laser)",
            "time": "19:30",
            "date": "20.11.2026",
            "row": 5,
            "seat": 8,
            "format": "IMAX 2D",
            "ticket_code": "TKT-INT-8842",
            "badge_type": "Билет в кино"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "movies", "movie_ticket", "Билет на фильм «Интерстеллар» (Ряд 5, Место 8)", json.dumps(details, ensure_ascii=False), 650.0, "confirmed"))

    # 2. Тест-драйв спорткара
    if "Porsche 911 Carrera S" in items_by_title:
        it = items_by_title["Porsche 911 Carrera S"]
        details = {
            "car": "Porsche 911 Carrera S",
            "date": "22.11.2026",
            "time": "14:00",
            "dealership": "Порше Центр Приморский (СПб)",
            "license_num": "77УА 992811",
            "phone": "+7 (999) 555-24-24",
            "badge_type": "Тест-драйв"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "cars", "test_drive", "Тест-драйв Porsche 911 Carrera S", json.dumps(details, ensure_ascii=False), 0.0, "confirmed"))

    # 3. Аренда книги
    if "Мастер и Маргарита" in items_by_title:
        it = items_by_title["Мастер и Маргарита"]
        details = {
            "book": "Мастер и Маргарита",
            "author": "Михаил Булгаков",
            "type": "Аренда по студенческому билету ИС-24",
            "due_date": "15.12.2026",
            "library": "Библиотека ИТ-факультета",
            "badge_type": "Аренда книги"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "books", "book_rent", "Аренда книги «Мастер и Маргарита»", json.dumps(details, ensure_ascii=False), 0.0, "confirmed"))

    # 4. Покупка курса
    if "Python-разработчик: от нуля до Middle" in items_by_title:
        it = items_by_title["Python-разработчик: от нуля до Middle"]
        details = {
            "course": "Python-разработчик: от нуля до Middle",
            "tariff": "С наставником и проверкой ДЗ",
            "mentor": "Алексей Соколов",
            "student_group": "ИС-24",
            "certificate": "Да (диплом гос. образца)",
            "badge_type": "Обучение"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "courses", "course_enroll", "Курс «Python-разработчик: от нуля до Middle»", json.dumps(details, ensure_ascii=False), 49900.0, "confirmed"))

    # 5. Покупка товара
    if "Механическая клавиатура Pastel Fox" in items_by_title:
        it = items_by_title["Механическая клавиатура Pastel Fox"]
        details = {
            "product": "Механическая клавиатура Pastel Fox",
            "quantity": 1,
            "address": "г. Москва, ул. Студенческая, д. 24, кв. 10",
            "track_number": "TRK-FOX-5510-RU",
            "payment": "Оплачено онлайн (СБП)",
            "badge_type": "Покупка товара"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "shop", "shop_buy", "Заказ №1042: Механическая клавиатура Pastel Fox", json.dumps(details, ensure_ascii=False), 8490.0, "confirmed"))

    # 6. Покупка игры
    if "Cyberpunk 2077" in items_by_title:
        it = items_by_title["Cyberpunk 2077"]
        details = {
            "game": "Cyberpunk 2077",
            "platform": "PC (Steam / GOG)",
            "license_key": "CP77-FOX9-K821-2026",
            "edition": "Phantom Liberty Edition",
            "badge_type": "Видеоигра"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "games", "game_buy", "Лицензия Cyberpunk 2077 Ultimate", json.dumps(details, ensure_ascii=False), 2499.0, "confirmed"))

    # 7. Заказ в ресторане
    if "Фирменный рамен с томлёной грудинкой" in items_by_title:
        it = items_by_title["Фирменный рамен с томлёной грудинкой"]
        details = {
            "dish": "Фирменный рамен с томлёной грудинкой",
            "portions": 2,
            "table_number": 4,
            "notes": "Поострее, дополнительное маринованное яйцо аджитама 🍜",
            "serving": "К столику №4 в зале",
            "badge_type": "Заказ ресторана"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "restaurant", "restaurant_order", "Заказ на кухню: Рамен (2 порции)", json.dumps(details, ensure_ascii=False), 1380.0, "confirmed"))

    # 8. Билет на трибуну стадиона
    if "ФК «Зенит»" in items_by_title:
        it = items_by_title["ФК «Зенит»"]
        details = {
            "event": "Матч РПЛ: ФК «Зенит» vs «Спартак»",
            "sector": "Сектор A (Трибуна VIP)",
            "row": 7,
            "seat": 14,
            "stadium": "Газпром Арена (СПб)",
            "ticket_code": "MATCH-ZEN-7714",
            "badge_type": "Билет на трибуну"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "sports", "sport_ticket", "Билет на трибуну: Зенит — Спартак (Сектор A, Ряд 7, Место 14)", json.dumps(details, ensure_ascii=False), 1800.0, "confirmed"))

    # 9. Тур на острова
    if "Мальдивский релакс" in items_by_title:
        it = items_by_title["Мальдивский релакс"]
        details = {
            "tour": "Мальдивский релакс (Атолл Северный Мале)",
            "dates": "05.12.2026 — 12.12.2026 (7 ночей)",
            "travelers": "2 взрослых",
            "hotel": "Overwater Villa 5* All Inclusive",
            "flight_pnr": "MAL-FLIGHT-9021",
            "badge_type": "Тур на острова"
        }
        cursor.execute("""
        INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, it["id"], "travel", "tour_booking", "Тур на Мальдивы (Вилла на воде)", json.dumps(details, ensure_ascii=False), 185000.0, "confirmed"))

    # Добавляем стартовые записи в электронный журнал студентов
    cursor.execute("SELECT id FROM users WHERE role = 'admin'")
    admin_row = cursor.fetchone()
    admin_id = admin_row["id"] if admin_row else 1

    # Иван Бойко
    if "Бойко Иван Александрович" in items_by_title:
        ivan_item = items_by_title["Бойко Иван Александрович"]
        journal_entries = [
            ("Веб-разработка на Python и Flask", 5, 0, "", "Блестящая разработка Лабораторной №1 и портала 10 каталогов! 🦊✨"),
            ("Реляционные базы данных и SQL", 5, 0, "", "Безупречная нормализация схем и защита от SQL-инъекций."),
            ("Архитектура информационных систем", 5, 0, "", "Отличная защита архитектурного проекта."),
            ("Информационная безопасность", 5, 0, "", "Практикум по криптографии и сессиям сдан досрочно.")
        ]
        for sub, gr, is_ab, reas, comm in journal_entries:
            cursor.execute("""
            INSERT INTO student_journal (student_item_id, subject, grade, is_absence, absence_reason, comment, recorded_by_id)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (ivan_item["id"], sub, gr, is_ab, reas, comm, admin_id))

    # Другие студенты группы ИС-24
    if "Алексеева Анна Сергеевна" in items_by_title:
        it = items_by_title["Алексеева Анна Сергеевна"]
        cursor.execute("""
        INSERT INTO student_journal (student_item_id, subject, grade, is_absence, absence_reason, comment, recorded_by_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (it["id"], "UI/UX Дизайн интерфейсов", 5, 0, "", "Идеальное цветовое решение и адаптивная верстка.", admin_id))

    if "Михайлов Кирилл Игоревич" in items_by_title:
        it = items_by_title["Михайлов Кирилл Игоревич"]
        cursor.execute("""
        INSERT INTO student_journal (student_item_id, subject, grade, is_absence, absence_reason, comment, recorded_by_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (it["id"], "Системное администрирование", None, 1, "Уважительная (Олимпиада)", "Освобожден по распоряжению деканата.", admin_id))

    conn.commit()


def create_order(user_id, item_id, catalog_key, order_type, title, details_dict, total_price=0.0):
    conn = get_db_connection()
    details_json = json.dumps(details_dict, ensure_ascii=False)
    cursor = conn.execute("""
    INSERT INTO orders (user_id, item_id, catalog_key, order_type, title, details_json, total_price, status)
    VALUES (?, ?, ?, ?, ?, ?, ?, 'confirmed')
    """, (user_id, item_id, catalog_key, order_type, title, details_json, total_price))
    order_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return order_id


def get_user_orders(user_id, catalog_key=None):
    conn = get_db_connection()
    if catalog_key:
        query = """
        SELECT o.*, c.title as item_title, c.icon as item_icon, c.image_url as item_image_url
        FROM orders o
        JOIN catalog_items c ON o.item_id = c.id
        WHERE o.user_id = ? AND o.catalog_key = ?
        ORDER BY o.created_at DESC
        """
        rows = conn.execute(query, (user_id, catalog_key)).fetchall()
    else:
        query = """
        SELECT o.*, c.title as item_title, c.icon as item_icon, c.image_url as item_image_url
        FROM orders o
        JOIN catalog_items c ON o.item_id = c.id
        WHERE o.user_id = ?
        ORDER BY o.created_at DESC
        """
        rows = conn.execute(query, (user_id,)).fetchall()
    conn.close()

    orders_list = []
    for r in rows:
        d = dict(r)
        try:
            d["details"] = json.loads(d["details_json"])
        except Exception:
            d["details"] = {}
        orders_list.append(d)
    return orders_list


def cancel_order(order_id, user_id=None):
    conn = get_db_connection()
    if user_id:
        conn.execute("UPDATE orders SET status = 'cancelled' WHERE id = ? AND user_id = ?", (order_id, user_id))
    else:
        conn.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()


def add_student_journal_entry(student_item_id, subject, grade, is_absence, absence_reason, comment, recorded_by_id):
    conn = get_db_connection()
    conn.execute("""
    INSERT INTO student_journal (student_item_id, subject, grade, is_absence, absence_reason, comment, recorded_by_id)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (student_item_id, subject, grade, is_absence, absence_reason, comment, recorded_by_id))
    conn.commit()
    conn.close()


def get_student_journal(student_item_id):
    conn = get_db_connection()
    rows = conn.execute("""
    SELECT j.*, u.full_name as teacher_name
    FROM student_journal j
    JOIN users u ON j.recorded_by_id = u.id
    WHERE j.student_item_id = ?
    ORDER BY j.created_at DESC
    """, (student_item_id,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_students_journal_stats():
    conn = get_db_connection()
    students = conn.execute("SELECT * FROM catalog_items WHERE catalog_key = 'students' ORDER BY id ASC").fetchall()
    result = []
    for s in students:
        s_dict = dict(s)
        journal = conn.execute("SELECT * FROM student_journal WHERE student_item_id = ? ORDER BY created_at DESC", (s["id"],)).fetchall()
        grades = [j["grade"] for j in journal if j["grade"] is not None and not j["is_absence"]]
        absences = sum(1 for j in journal if j["is_absence"])
        avg_grade = round(sum(grades) / len(grades), 2) if grades else None
        s_dict["journal"] = [dict(j) for j in journal]
        s_dict["grades"] = grades
        s_dict["absences"] = absences
        s_dict["avg_grade"] = avg_grade
        result.append(s_dict)
    conn.close()
    return result


if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")
