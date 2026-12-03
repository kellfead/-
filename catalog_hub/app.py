import os
import json
import random
from datetime import datetime, timedelta
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from database import (
    get_db_connection, CATALOG_METADATA, init_db, get_item_image_url,
    create_order, get_user_orders, cancel_order,
    add_student_journal_entry, get_student_journal, get_all_students_journal_stats
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "super-cozy-furry-secret-key-2026")

# Убеждаемся, что база данных инициализирована
init_db()


# ==================== ХЕЛПЕРЫ И ДЕКОРАТОРЫ ====================

def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if user and not user["is_active"]:
        session.clear()
        return None
    return user


@app.context_processor
def inject_global_data():
    user = get_current_user()
    fav_count = 0
    orders_count = 0
    if user:
        conn = get_db_connection()
        fav_row = conn.execute("SELECT COUNT(*) as cnt FROM favorites WHERE user_id = ?", (user["id"],)).fetchone()
        fav_count = fav_row["cnt"] if fav_row else 0
        ord_row = conn.execute("SELECT COUNT(*) as cnt FROM orders WHERE user_id = ? AND status != 'cancelled'", (user["id"],)).fetchone()
        orders_count = ord_row["cnt"] if ord_row else 0
        conn.close()
    return {
        "current_user": user,
        "catalogs": CATALOG_METADATA,
        "fav_count": fav_count,
        "orders_count": orders_count
    }


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("user_id"):
            flash("Пожалуйста, войдите в систему для доступа к этой странице.", "warning")
            return redirect(url_for("login", next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user or user["role"] != "admin":
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


# ==================== ГЛАВНАЯ СТРАНИЦА И ХАБ 10 КАТАЛОГОВ ====================

@app.route("/")
def index():
    conn = get_db_connection()
    # Считаем количество элементов в каждом каталоге
    counts_raw = conn.execute("""
        SELECT catalog_key, COUNT(*) as cnt 
        FROM catalog_items 
        GROUP BY catalog_key
    """).fetchall()
    counts = {row["catalog_key"]: row["cnt"] for row in counts_raw}

    # Общие счетчики
    total_items = conn.execute("SELECT COUNT(*) as cnt FROM catalog_items").fetchone()["cnt"]
    total_users = conn.execute("SELECT COUNT(*) as cnt FROM users").fetchone()["cnt"]
    total_tasks = conn.execute("SELECT COUNT(*) as cnt FROM kanban_tasks").fetchone()["cnt"]
    
    # Последние добавленные позиции в системе
    recent_items = conn.execute("""
        SELECT * FROM catalog_items 
        ORDER BY id DESC LIMIT 6
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        catalog_counts=counts,
        total_items=total_items,
        total_users=total_users,
        total_tasks=total_tasks,
        recent_items=recent_items
    )


# ==================== ПРОСМОТР И ФИЛЬТРАЦИЯ КАТАЛОГОВ ====================

@app.route("/catalog/<catalog_key>")
def catalog_view(catalog_key):
    if catalog_key not in CATALOG_METADATA:
        abort(404)

    meta = CATALOG_METADATA[catalog_key]
    search_query = request.args.get("query", "").strip()
    filter_extra = request.args.get("filter", "").strip()
    sort_by = request.args.get("sort", "id_desc")

    conn = get_db_connection()

    # Собираем список доступных фильтров (extra_value) для кнопок
    extras_raw = conn.execute("""
        SELECT DISTINCT extra_value 
        FROM catalog_items 
        WHERE catalog_key = ? 
        ORDER BY extra_value
    """, (catalog_key,)).fetchall()
    available_filters = [r["extra_value"] for r in extras_raw]

    # Базовый запрос
    query_sql = "SELECT * FROM catalog_items WHERE catalog_key = ?"
    params = [catalog_key]

    if search_query:
        query_sql += " AND (title LIKE ? OR subtitle LIKE ? OR description LIKE ?)"
        like_val = f"%{search_query}%"
        params.extend([like_val, like_val, like_val])

    if filter_extra:
        query_sql += " AND extra_value = ?"
        params.append(filter_extra)

    # Сортировка
    if sort_by == "title_asc":
        query_sql += " ORDER BY title ASC"
    elif sort_by == "title_desc":
        query_sql += " ORDER BY title DESC"
    elif sort_by == "num_asc":
        query_sql += " ORDER BY num_value ASC"
    elif sort_by == "num_desc":
        query_sql += " ORDER BY num_value DESC"
    else:
        query_sql += " ORDER BY id DESC"

    items = conn.execute(query_sql, params).fetchall()

    # Список ID избранных позиций для текущего пользователя
    user_fav_ids = set()
    current_user = get_current_user()
    if current_user:
        favs = conn.execute("SELECT item_id FROM favorites WHERE user_id = ?", (current_user["id"],)).fetchall()
        user_fav_ids = {f["item_id"] for f in favs}

    conn.close()

    return render_template(
        "catalog_view.html",
        catalog_key=catalog_key,
        meta=meta,
        items=items,
        available_filters=available_filters,
        current_filter=filter_extra,
        search_query=search_query,
        sort_by=sort_by,
        user_fav_ids=user_fav_ids
    )


# ==================== ДЕТАЛЬНАЯ ИНФОРМАЦИЯ ====================

@app.route("/catalog/<catalog_key>/<int:item_id>")
def item_detail(catalog_key, item_id):
    if catalog_key not in CATALOG_METADATA:
        abort(404)

    conn = get_db_connection()
    item = conn.execute("""
        SELECT * FROM catalog_items 
        WHERE id = ? AND catalog_key = ?
    """, (item_id, catalog_key)).fetchone()

    if not item:
        conn.close()
        abort(404)

    meta = CATALOG_METADATA[catalog_key]
    
    # Проверка, в избранном ли у текущего пользователя
    is_favorite = False
    current_user = get_current_user()
    active_orders = []
    if current_user:
        fav = conn.execute("""
            SELECT id FROM favorites 
            WHERE user_id = ? AND item_id = ?
        """, (current_user["id"], item_id)).fetchone()
        is_favorite = bool(fav)
        all_user_orders = get_user_orders(current_user["id"], catalog_key)
        active_orders = [o for o in all_user_orders if o["item_id"] == item_id and o["status"] != 'cancelled']

    conn.close()

    journal_entries = []
    student_stats = {"avg_grade": None, "absences": 0}
    if catalog_key == "students":
        journal_entries = get_student_journal(item_id)
        grades = [j["grade"] for j in journal_entries if j["grade"] is not None and not j["is_absence"]]
        absences = sum(1 for j in journal_entries if j["is_absence"])
        student_stats["grades"] = grades
        student_stats["absences"] = absences
        student_stats["avg_grade"] = round(sum(grades) / len(grades), 2) if grades else None

    return render_template(
        "item_detail.html",
        item=item,
        meta=meta,
        catalog_key=catalog_key,
        is_favorite=is_favorite,
        active_orders=active_orders,
        journal_entries=journal_entries,
        student_stats=student_stats
    )


# ==================== ОФОРМЛЕНИЕ ЗАКАЗОВ, БИЛЕТОВ, АРЕНДЫ И ТЕСТ-ДРАЙВОВ ====================

@app.route("/item/<int:item_id>/action", methods=["POST"])
@login_required
def item_action(item_id):
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM catalog_items WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    if not item:
        abort(404)

    catalog_key = item["catalog_key"]
    current_user = get_current_user()
    action_type = request.form.get("action_type", "")

    # 1. КНИГИ: Аренда или Покупка
    if catalog_key == "books":
        if action_type == "buy":
            address = request.form.get("address", "Самовывоз из библиотеки ИС-24").strip()
            format_book = request.form.get("format", "Твёрдый переплёт").strip()
            total_price = 650.0
            details = {
                "book": item["title"],
                "author": item["subtitle"],
                "format": format_book,
                "address": address,
                "badge_type": "Купленная книга"
            }
            create_order(current_user["id"], item_id, catalog_key, "book_buy", f"Покупка книги «{item['title']}»", details, total_price)
            flash(f"🎉 Вы успешно купили книгу «{item['title']}» ({format_book})! Заказ сохранён в личном кабинете. ✨", "success")
        else:
            days = int(request.form.get("days", 14))
            due_date = (datetime.now() + timedelta(days=days)).strftime("%d.%m.%Y")
            details = {
                "book": item["title"],
                "author": item["subtitle"],
                "days": days,
                "due_date": due_date,
                "library": "Студенческая библиотека ИС-24",
                "badge_type": "Аренда книги"
            }
            create_order(current_user["id"], item_id, catalog_key, "book_rent", f"Аренда книги «{item['title']}» на {days} дней", details, 0.0)
            flash(f"📚 Книга «{item['title']}» успешно взята в аренду до {due_date}! Читайте с удовольствием, ня~ :3", "success")

    # 2. ИНТЕРНЕТ-МАГАЗИН (МЕБЕЛЬ И ГАДЖЕТЫ): Покупка товара
    elif catalog_key == "shop":
        try:
            qty = max(1, int(request.form.get("quantity", 1)))
        except ValueError:
            qty = 1
        address = request.form.get("address", "г. Москва, ул. Студенческая, д. 24, кв. 10").strip()
        payment_method = request.form.get("payment_method", "Карта онлайн (СБП)").strip()
        track_number = f"TRK-{random.randint(1000, 9999)}-2026-RU"
        total_price = float(item["num_value"]) * qty
        details = {
            "product": item["title"],
            "category": item["subtitle"],
            "quantity": qty,
            "address": address,
            "payment": payment_method,
            "track_number": track_number,
            "badge_type": "Товар / Мебель"
        }
        create_order(current_user["id"], item_id, catalog_key, "shop_buy", f"Заказ: {item['title']} ({qty} шт.)", details, total_price)
        flash(f"🛍️ Товар «{item['title']}» ({qty} шт.) успешно заказан! Трек-номер доставки: {track_number}. ✨", "success")

    # 3. ФИЛЬМЫ: Бронирование билета в кино с рядом и местом
    elif catalog_key == "movies":
        hall = request.form.get("hall", "Зал 1 (IMAX Laser)").strip()
        time_slot = request.form.get("time_slot", "19:30").strip()
        date_slot = request.form.get("date_slot", "20.11.2026").strip()
        try:
            row_num = max(1, min(10, int(request.form.get("row_num", 5))))
            seat_num = max(1, min(20, int(request.form.get("seat_num", 8))))
        except ValueError:
            row_num, seat_num = 5, 8
        ticket_code = f"TKT-MOV-{random.randint(1000, 9999)}"
        total_price = 550.0
        details = {
            "movie": item["title"],
            "hall": hall,
            "date": date_slot,
            "time": time_slot,
            "row": row_num,
            "seat": seat_num,
            "ticket_code": ticket_code,
            "badge_type": "Билет в кино"
        }
        create_order(current_user["id"], item_id, catalog_key, "movie_ticket", f"Билет на фильм «{item['title']}» (Ряд {row_num}, Место {seat_num})", details, total_price)
        flash(f"🎬 Билет подтверждён! Фильм: «{item['title']}» | {hall} | РЯД: {row_num}, МЕСТО: {seat_num} | Код билета: {ticket_code} 🍿", "success")

    # 4. АВТОМОБИЛИ: Запись на тест-драйв
    elif catalog_key == "cars":
        drive_date = request.form.get("drive_date", "22.11.2026").strip()
        drive_time = request.form.get("drive_time", "14:00").strip()
        dealership = request.form.get("dealership", "Премиум Моторс Центр").strip()
        phone = request.form.get("phone", "+7 (999) 555-24-24").strip()
        license_num = request.form.get("license_num", "77УА 992811").strip()
        details = {
            "car": item["title"],
            "date": drive_date,
            "time": drive_time,
            "dealership": dealership,
            "phone": phone,
            "license_num": license_num,
            "badge_type": "Тест-драйв"
        }
        create_order(current_user["id"], item_id, catalog_key, "test_drive", f"Тест-драйв {item['title']} ({drive_date} {drive_time})", details, 0.0)
        flash(f"🏎️ Вы успешно записаны на тест-драйв {item['title']}! Дата: {drive_date} в {drive_time}. Центр: {dealership}. Менеджер позвонит на {phone}.", "success")

    # 5. КУРСЫ: Запись / покупка курса по программированию
    elif catalog_key == "courses":
        tariff = request.form.get("tariff", "С наставником и проверкой ДЗ").strip()
        multiplier = 1.3 if "наставник" in tariff.lower() else 1.0
        base_price = float(item["num_value"]) * 250 if item["num_value"] > 0 else 39900.0
        total_price = round(base_price * multiplier, 0)
        student_name = request.form.get("student_name", current_user["full_name"]).strip()
        details = {
            "course": item["title"],
            "tariff": tariff,
            "mentor": item["subtitle"],
            "student_name": student_name,
            "badge_type": "Курс программирования"
        }
        create_order(current_user["id"], item_id, catalog_key, "course_enroll", f"Курс: {item['title']} ({tariff})", details, total_price)
        flash(f"💻 Запись на курс «{item['title']}» подтверждена! Тариф: {tariff}. Доступ открыт в личном кабинете. ✨", "success")

    # 6. ТУРЫ / ПУТЕШЕСТВИЯ: Покупка билетов на острова
    elif catalog_key == "travel":
        tour_dates = request.form.get("dates", "05.12.2026 — 12.12.2026").strip()
        travelers = request.form.get("travelers", "2 человека").strip()
        hotel_type = request.form.get("hotel", "Вилла на воде 5* All Inclusive").strip()
        pnr = f"PNR-{random.randint(10000, 99999)}"
        total_price = float(item["num_value"])
        details = {
            "tour": item["title"],
            "destination": item["subtitle"],
            "dates": tour_dates,
            "travelers": travelers,
            "hotel": hotel_type,
            "flight_pnr": pnr,
            "badge_type": "Тур на острова"
        }
        create_order(current_user["id"], item_id, catalog_key, "tour_booking", f"Тур: {item['title']} ({travelers})", details, total_price)
        flash(f"✈️ Билеты и ваучер на тур «{item['title']}» успешно оформлены! Код бронирования PNR: {pnr}. Счастливого пути! 🏝️", "success")

    # 7. ВИДЕОИГРЫ: Покупка лицензионного ключа
    elif catalog_key == "games":
        platform = request.form.get("platform", "PC (Steam / GOG)").strip()
        edition = request.form.get("edition", "Standard Edition").strip()
        license_key = f"{item['title'][:4].upper()}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}-2026"
        total_price = 2499.0
        details = {
            "game": item["title"],
            "platform": platform,
            "edition": edition,
            "license_key": license_key,
            "badge_type": "Видеоигра"
        }
        create_order(current_user["id"], item_id, catalog_key, "game_buy", f"Игра: {item['title']} ({platform})", details, total_price)
        flash(f"🎮 Игра «{item['title']}» успешно приобретена! Лицензионный ключ: {license_key}. Добавлено в библиотеку! 🕹️", "success")

    # 8. РЕСТОРАН: Заказ блюда
    elif catalog_key == "restaurant":
        order_mode = request.form.get("order_mode", "table").strip()
        try:
            portions = max(1, int(request.form.get("portions", 1)))
        except ValueError:
            portions = 1
        table_num = request.form.get("table_number", "4").strip()
        delivery_addr = request.form.get("delivery_address", "").strip()
        notes = request.form.get("notes", "").strip() or "Без лука, подать горячим"
        total_price = float(item["num_value"]) * portions
        details = {
            "dish": item["title"],
            "portions": portions,
            "order_mode": "В зале (Стол)" if order_mode == "table" else "Доставка",
            "table_number": table_num if order_mode == "table" else None,
            "address": delivery_addr if order_mode != "table" else None,
            "notes": notes,
            "cooking_time": item["extra_value"],
            "badge_type": "Заказ ресторана"
        }
        create_order(current_user["id"], item_id, catalog_key, "restaurant_order", f"Заказ: {item['title']} ({portions} порц.)", details, total_price)
        flash(f"🍲 Заказ на «{item['title']}» ({portions} порц.) передан шеф-повару! Время приготовления: {item['extra_value']} мин. Приятного аппетита! 😋", "success")

    # 9. СПОРТ: Билет на трибуну ЛИБО запись на соревнование
    elif catalog_key == "sports":
        sport_mode = request.form.get("sport_mode", "ticket").strip()
        if sport_mode == "ticket":
            sector = request.form.get("sector", "Сектор A (Центральная трибуна)").strip()
            try:
                row_num = max(1, min(20, int(request.form.get("row_num", 7))))
                seat_num = max(1, min(40, int(request.form.get("seat_num", 14))))
            except ValueError:
                row_num, seat_num = 7, 14
            ticket_code = f"TKT-STAD-{random.randint(1000, 9999)}"
            total_price = 1500.0
            details = {
                "team": item["title"],
                "sector": sector,
                "row": row_num,
                "seat": seat_num,
                "ticket_code": ticket_code,
                "mode": "Билет болельщика на трибуну",
                "badge_type": "Билет на трибуну"
            }
            create_order(current_user["id"], item_id, catalog_key, "sport_ticket", f"Билет на матч «{item['title']}» ({sector}, Ряд {row_num}, Место {seat_num})", details, total_price)
            flash(f"🏆 Билет на трибуну оформлен! Клуб: {item['title']} | {sector} | РЯД: {row_num}, МЕСТО: {seat_num} | Код: {ticket_code} ⚽", "success")
        else:
            role = request.form.get("athlete_role", "Основной состав / Игрок").strip()
            category = request.form.get("athlete_category", "Студенческая лига ИС-24").strip()
            details = {
                "team": item["title"],
                "role": role,
                "category": category,
                "mode": "Заявка на участие спортсмена",
                "badge_type": "Участник соревнований"
            }
            create_order(current_user["id"], item_id, catalog_key, "sport_participant", f"Заявка на соревнование: {item['title']} ({role})", details, 0.0)
            flash(f"🏅 Вы успешно зарегистрированы как {role} в состав команды «{item['title']}» ({category})! Удачи на соревнованиях!", "success")

    return redirect(url_for("item_detail", catalog_key=catalog_key, item_id=item_id))


# ==================== ЛИЧНЫЙ КАБИНЕТ: ВСЕ ЗАКАЗЫ И БРОНИРОВАНИЯ ====================

@app.route("/my-orders")
@login_required
def my_orders():
    current_user = get_current_user()
    current_filter = request.args.get("category", "").strip()

    all_orders = get_user_orders(current_user["id"])
    
    category_counts = {}
    for o in all_orders:
        ck = o["catalog_key"]
        category_counts[ck] = category_counts.get(ck, 0) + 1

    if current_filter and current_filter in CATALOG_METADATA:
        filtered_orders = [o for o in all_orders if o["catalog_key"] == current_filter]
    else:
        filtered_orders = all_orders

    return render_template(
        "my_orders.html",
        orders=filtered_orders,
        all_orders_count=len(all_orders),
        current_filter=current_filter,
        category_counts=category_counts,
        catalogs=CATALOG_METADATA
    )


@app.route("/order/<int:order_id>/cancel", methods=["POST"])
@login_required
def order_cancel(order_id):
    current_user = get_current_user()
    cancel_order(order_id, current_user["id"])
    flash("Бронирование / заказ успешно отменён.", "info")
    return redirect(url_for("my_orders"))


# ==================== ЭЛЕКТРОННЫЙ ЖУРНАЛ СТУДЕНТОВ ====================

@app.route("/students/journal")
def students_journal():
    current_user = get_current_user()
    students_data = get_all_students_journal_stats()
    return render_template(
        "students_journal.html",
        students_data=students_data,
        is_admin=(current_user and current_user["role"] == "admin")
    )


@app.route("/admin/student/<int:student_id>/grade", methods=["POST"])
@admin_required
def student_add_grade(student_id):
    subject = request.form.get("subject", "").strip()
    try:
        grade = int(request.form.get("grade", 5))
    except ValueError:
        grade = 5
    comment = request.form.get("comment", "").strip()
    current_user = get_current_user()

    if not subject:
        flash("Укажите наименование дисциплины!", "danger")
        return redirect(request.referrer or url_for("students_journal"))

    add_student_journal_entry(student_id, subject, grade, 0, "", comment, current_user["id"])
    flash(f"Оценка {grade} по дисциплине «{subject}» успешно выставлена! ✨", "success")
    return redirect(request.referrer or url_for("students_journal"))


@app.route("/admin/student/<int:student_id>/absence", methods=["POST"])
@admin_required
def student_add_absence(student_id):
    subject = request.form.get("subject", "").strip()
    reason = request.form.get("reason", "Без уважительной причины").strip()
    comment = request.form.get("comment", "").strip()
    current_user = get_current_user()

    if not subject:
        flash("Укажите наименование дисциплины!", "danger")
        return redirect(request.referrer or url_for("students_journal"))

    add_student_journal_entry(student_id, subject, None, 1, reason, comment, current_user["id"])
    flash(f"Прогул («Н-ка») по дисциплине «{subject}» успешно зафиксирован.", "warning")
    return redirect(request.referrer or url_for("students_journal"))


@app.route("/admin/journal/<int:entry_id>/delete", methods=["POST"])
@admin_required
def journal_entry_delete(entry_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM student_journal WHERE id = ?", (entry_id,))
    conn.commit()
    conn.close()
    flash("Запись удалена из электронного журнала.", "info")
    return redirect(request.referrer or url_for("students_journal"))


# ==================== CRUD ДЛЯ АДМИНИСТРАТОРА ====================

@app.route("/catalog/<catalog_key>/add", methods=["GET", "POST"])
@admin_required
def item_add(catalog_key):
    if catalog_key not in CATALOG_METADATA:
        abort(404)

    meta = CATALOG_METADATA[catalog_key]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subtitle = request.form.get("subtitle", "").strip()
        num_value_raw = request.form.get("num_value", "0").strip()
        extra_value = request.form.get("extra_value", "").strip()
        description = request.form.get("description", "").strip()
        icon = request.form.get("icon", meta["icon"]).strip() or meta["icon"]
        image_url = request.form.get("image_url", "").strip() or get_item_image_url(catalog_key, title)

        if not title or not subtitle:
            flash("Пожалуйста, заполните все обязательные поля!", "danger")
            return render_template("item_form.html", meta=meta, catalog_key=catalog_key, is_edit=False)

        try:
            num_value = float(num_value_raw)
        except ValueError:
            num_value = 0.0

        conn = get_db_connection()
        conn.execute("""
            INSERT INTO catalog_items (catalog_key, title, subtitle, num_value, extra_value, description, icon, image_url)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (catalog_key, title, subtitle, num_value, extra_value, description, icon, image_url))
        conn.commit()
        conn.close()

        flash(f"Позиция «{title}» успешно добавлена в {meta['name']}! ✨", "success")
        return redirect(url_for("catalog_view", catalog_key=catalog_key))

    return render_template("item_form.html", meta=meta, catalog_key=catalog_key, is_edit=False)


@app.route("/item/<int:item_id>/edit", methods=["GET", "POST"])
@admin_required
def item_edit(item_id):
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM catalog_items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        abort(404)

    catalog_key = item["catalog_key"]
    meta = CATALOG_METADATA[catalog_key]

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        subtitle = request.form.get("subtitle", "").strip()
        num_value_raw = request.form.get("num_value", "0").strip()
        extra_value = request.form.get("extra_value", "").strip()
        description = request.form.get("description", "").strip()
        icon = request.form.get("icon", item["icon"]).strip() or item["icon"]
        image_url = request.form.get("image_url", "").strip() or item["image_url"] or get_item_image_url(catalog_key, title)

        try:
            num_value = float(num_value_raw)
        except ValueError:
            num_value = item["num_value"]

        conn.execute("""
            UPDATE catalog_items 
            SET title = ?, subtitle = ?, num_value = ?, extra_value = ?, description = ?, icon = ?, image_url = ?
            WHERE id = ?
        """, (title, subtitle, num_value, extra_value, description, icon, image_url, item_id))
        conn.commit()
        conn.close()

        flash(f"Запись «{title}» успешно обновлена!", "success")
        return redirect(url_for("item_detail", catalog_key=catalog_key, item_id=item_id))

    conn.close()
    return render_template("item_form.html", meta=meta, catalog_key=catalog_key, item=item, is_edit=True)


@app.route("/item/<int:item_id>/delete", methods=["POST"])
@admin_required
def item_delete(item_id):
    conn = get_db_connection()
    item = conn.execute("SELECT * FROM catalog_items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        abort(404)

    catalog_key = item["catalog_key"]
    title = item["title"]
    conn.execute("DELETE FROM catalog_items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()

    flash(f"Позиция «{title}» удалена из каталога.", "info")
    return redirect(url_for("catalog_view", catalog_key=catalog_key))


# ==================== КАНБАН-ДОСКА (ДЛЯ ВСЕХ И АДМИНА) ====================

@app.route("/kanban")
@login_required
def kanban_board():
    catalog_filter = request.args.get("catalog", "").strip()
    priority_filter = request.args.get("priority", "").strip()

    conn = get_db_connection()
    users = conn.execute("SELECT id, username, full_name, role FROM users WHERE is_active = 1").fetchall()

    sql = """
        SELECT k.*, 
               u_creator.username as creator_username, u_creator.full_name as creator_name,
               u_assignee.username as assignee_username, u_assignee.full_name as assignee_name
        FROM kanban_tasks k
        LEFT JOIN users u_creator ON k.created_by_id = u_creator.id
        LEFT JOIN users u_assignee ON k.assigned_to_id = u_assignee.id
        WHERE 1=1
    """
    params = []

    if catalog_filter:
        sql += " AND k.catalog_key = ?"
        params.append(catalog_filter)

    if priority_filter:
        sql += " AND k.priority = ?"
        params.append(priority_filter)

    sql += " ORDER BY k.id DESC"
    all_tasks = conn.execute(sql, params).fetchall()
    conn.close()

    # Распределяем по колонкам
    columns = {
        "todo": [t for t in all_tasks if t["status"] == "todo"],
        "in_progress": [t for t in all_tasks if t["status"] == "in_progress"],
        "review": [t for t in all_tasks if t["status"] == "review"],
        "done": [t for t in all_tasks if t["status"] == "done"]
    }

    return render_template(
        "kanban.html",
        columns=columns,
        users=users,
        current_catalog=catalog_filter,
        current_priority=priority_filter
    )


@app.route("/kanban/create", methods=["POST"])
@login_required
def kanban_create():
    user = get_current_user()
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    priority = request.form.get("priority", "medium")
    catalog_key = request.form.get("catalog_key", "general")
    assigned_to_id = request.form.get("assigned_to_id")

    if not title:
        flash("Название задачи обязательно!", "danger")
        return redirect(url_for("kanban_board"))

    # Обычный пользователь может назначить только себе, админ — кому угодно
    if user["role"] != "admin" or not assigned_to_id:
        assigned_to_id = user["id"]
    else:
        assigned_to_id = int(assigned_to_id)

    conn = get_db_connection()
    conn.execute("""
        INSERT INTO kanban_tasks (title, description, status, priority, catalog_key, created_by_id, assigned_to_id)
        VALUES (?, ?, 'todo', ?, ?, ?, ?)
    """, (title, description, priority, catalog_key, user["id"], assigned_to_id))
    conn.commit()
    conn.close()

    flash("Задача успешно добавлена на доску! 🐾", "success")
    return redirect(url_for("kanban_board"))


@app.route("/kanban/<int:task_id>/move", methods=["POST"])
@login_required
def kanban_move(task_id):
    new_status = request.form.get("status")
    if new_status not in ["todo", "in_progress", "review", "done"]:
        abort(400)

    user = get_current_user()
    conn = get_db_connection()
    task = conn.execute("SELECT * FROM kanban_tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        conn.close()
        abort(404)

    # Разрешено перемещать владельцу задачи, исполнителю или админу
    if user["role"] != "admin" and task["created_by_id"] != user["id"] and task["assigned_to_id"] != user["id"]:
        conn.close()
        flash("Вы можете перемещать только свои задачи!", "warning")
        return redirect(url_for("kanban_board"))

    conn.execute("UPDATE kanban_tasks SET status = ? WHERE id = ?", (new_status, task_id))
    conn.commit()
    conn.close()

    return redirect(url_for("kanban_board"))


@app.route("/kanban/<int:task_id>/delete", methods=["POST"])
@login_required
def kanban_delete(task_id):
    user = get_current_user()
    conn = get_db_connection()
    task = conn.execute("SELECT * FROM kanban_tasks WHERE id = ?", (task_id,)).fetchone()
    if not task:
        conn.close()
        abort(404)

    if user["role"] != "admin" and task["created_by_id"] != user["id"]:
        conn.close()
        flash("У вас нет прав для удаления этой задачи!", "danger")
        return redirect(url_for("kanban_board"))

    conn.execute("DELETE FROM kanban_tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    flash("Задача удалена с доски.", "info")
    return redirect(url_for("kanban_board"))


# ==================== ИЗБРАННОЕ ====================

@app.route("/favorites")
@login_required
def favorites_page():
    user = get_current_user()
    catalog_filter = request.args.get("catalog", "").strip()
    conn = get_db_connection()

    sql = """
        SELECT c.*, f.created_at as fav_date
        FROM favorites f
        JOIN catalog_items c ON f.item_id = c.id
        WHERE f.user_id = ?
    """
    params = [user["id"]]

    if catalog_filter:
        sql += " AND c.catalog_key = ?"
        params.append(catalog_filter)

    sql += " ORDER BY f.id DESC"
    fav_items = conn.execute(sql, params).fetchall()

    # Считаем количество по каждому каталогу
    fav_counts_raw = conn.execute("""
        SELECT c.catalog_key, COUNT(*) as cnt
        FROM favorites f
        JOIN catalog_items c ON f.item_id = c.id
        WHERE f.user_id = ?
        GROUP BY c.catalog_key
    """, (user["id"],)).fetchall()
    fav_counts = {r["catalog_key"]: r["cnt"] for r in fav_counts_raw}
    total_favs = sum(fav_counts.values())

    conn.close()

    return render_template(
        "favorites.html",
        fav_items=fav_items,
        fav_counts=fav_counts,
        total_favs=total_favs,
        current_catalog=catalog_filter
    )


@app.route("/favorite/toggle/<int:item_id>", methods=["POST"])
@login_required
def favorite_toggle(item_id):
    user = get_current_user()
    conn = get_db_connection()
    fav = conn.execute("SELECT id FROM favorites WHERE user_id = ? AND item_id = ?", (user["id"], item_id)).fetchone()

    if fav:
        conn.execute("DELETE FROM favorites WHERE id = ?", (fav["id"],))
        flash("Удалено из избранного", "info")
    else:
        conn.execute("INSERT INTO favorites (user_id, item_id) VALUES (?, ?)", (user["id"], item_id))
        flash("Добавлено в избранное! ❤️", "success")

    conn.commit()
    conn.close()

    next_url = request.form.get("next") or request.referrer or url_for("index")
    return redirect(next_url)


# ==================== ГЛОБАЛЬНЫЙ ПОИСК ====================

@app.route("/search")
def global_search():
    q = request.args.get("q", "").strip()
    if not q:
        return render_template("search_results.html", results=[], query="")

    conn = get_db_connection()
    like_q = f"%{q}%"
    results = conn.execute("""
        SELECT * FROM catalog_items
        WHERE title LIKE ? OR subtitle LIKE ? OR extra_value LIKE ? OR description LIKE ?
        ORDER BY id DESC LIMIT 50
    """, (like_q, like_q, like_q, like_q)).fetchall()
    conn.close()

    return render_template("search_results.html", results=results, query=q)


# ==================== ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ ====================

@app.route("/profile")
@login_required
def profile():
    user = get_current_user()
    conn = get_db_connection()

    # Избранное пользователя
    fav_items = conn.execute("""
        SELECT c.*, f.created_at as fav_date
        FROM favorites f
        JOIN catalog_items c ON f.item_id = c.id
        WHERE f.user_id = ?
        ORDER BY f.id DESC
    """, (user["id"],)).fetchall()

    # Задачи пользователя на Канбан-доске
    user_tasks = conn.execute("""
        SELECT * FROM kanban_tasks 
        WHERE assigned_to_id = ? OR created_by_id = ?
        ORDER BY id DESC
    """, (user["id"], user["id"])).fetchall()

    conn.close()

    return render_template(
        "profile.html",
        user=user,
        fav_items=fav_items,
        user_tasks=user_tasks
    )


# ==================== АДМИН-ПАНЕЛЬ ====================

@app.route("/admin")
@admin_required
def admin_panel():
    conn = get_db_connection()
    users = conn.execute("SELECT * FROM users ORDER BY id ASC").fetchall()

    # Статистика по каталогам
    stats = conn.execute("""
        SELECT catalog_key, COUNT(*) as count 
        FROM catalog_items 
        GROUP BY catalog_key
    """).fetchall()

    task_stats = conn.execute("""
        SELECT status, COUNT(*) as count 
        FROM kanban_tasks 
        GROUP BY status
    """).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        users=users,
        stats=stats,
        task_stats=task_stats
    )


@app.route("/admin/user/<int:user_id>/toggle-status", methods=["POST"])
@admin_required
def admin_toggle_user_status(user_id):
    current = get_current_user()
    if current["id"] == user_id:
        flash("Вы не можете заблокировать собственную учётную запись!", "warning")
        return redirect(url_for("admin_panel"))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        abort(404)

    new_status = 0 if user["is_active"] else 1
    conn.execute("UPDATE users SET is_active = ? WHERE id = ?", (new_status, user_id))
    conn.commit()
    conn.close()

    action = "разблокирован" if new_status else "заблокирован"
    flash(f"Пользователь {user['username']} успешно {action}.", "info")
    return redirect(url_for("admin_panel"))


@app.route("/admin/user/<int:user_id>/toggle-role", methods=["POST"])
@admin_required
def admin_toggle_user_role(user_id):
    current = get_current_user()
    if current["id"] == user_id:
        flash("Вы не можете изменить свою собственную роль!", "warning")
        return redirect(url_for("admin_panel"))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        abort(404)

    new_role = "user" if user["role"] == "admin" else "admin"
    conn.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
    conn.commit()
    conn.close()

    flash(f"Роль пользователя {user['username']} изменена на {new_role}.", "success")
    return redirect(url_for("admin_panel"))


# ==================== АУТЕНТИФИКАЦИЯ ====================

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "")
        full_name = request.form.get("full_name", "").strip()

        if not username or not email or not password or not full_name:
            flash("Пожалуйста, заполните все обязательные поля!", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Пароль должен быть длиной не менее 6 символов!", "danger")
            return render_template("register.html")

        if password != confirm:
            flash("Введённые пароли не совпадают!", "danger")
            return render_template("register.html")

        conn = get_db_connection()
        existing = conn.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username, email)).fetchone()
        if existing:
            conn.close()
            flash("Пользователь с таким логином или Email уже существует!", "danger")
            return render_template("register.html")

        pwd_hash = generate_password_hash(password)
        conn.execute("""
            INSERT INTO users (username, email, password_hash, full_name, role)
            VALUES (?, ?, ?, ?, 'user')
        """, (username, email, pwd_hash, full_name))
        conn.commit()

        new_user = conn.execute("SELECT id, username, role FROM users WHERE username = ?", (username,)).fetchone()
        session["user_id"] = new_user["id"]
        session["role"] = new_user["role"]
        conn.close()

        flash(f"Добро пожаловать, {full_name}! Регистрация прошла успешно ✨", "success")
        return redirect(url_for("index"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("index"))

    if request.method == "POST":
        login_input = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute("""
            SELECT * FROM users 
            WHERE username = ? OR email = ?
        """, (login_input, login_input)).fetchone()
        conn.close()

        if not user or not check_password_hash(user["password_hash"], password):
            flash("Неверный логин или пароль!", "danger")
            return render_template("login.html")

        if not user["is_active"]:
            flash("Ваша учётная запись заблокирована администратором.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["role"] = user["role"]
        flash(f"Рады видеть вас снова, {user['full_name']}! 🐾", "success")

        next_page = request.args.get("next")
        return redirect(next_page or url_for("index"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Вы успешно вышли из учётной записи.", "info")
    return redirect(url_for("index"))


# ==================== ОБРАБОТЧИКИ ОШИБОК ====================

@app.errorhandler(403)
def forbidden_error(e):
    return render_template("error.html", code=403, title="Доступ запрещён", message="У вас недостаточно прав для просмотра этого раздела."), 403


@app.errorhandler(404)
def not_found_error(e):
    return render_template("error.html", code=404, title="Страница не найдена", message="Запрошенный ресурс, каталог или позиция не существует."), 404


if __name__ == "__main__":
    app.run(debug=True, port=5000)
