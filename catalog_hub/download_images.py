import os
import urllib.request
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "static", "images")
os.makedirs(IMG_DIR, exist_ok=True)

# Словарь картинок Unsplash (прямые качественные фото)
CATALOG_COVERS = {
    "books": "https://images.unsplash.com/photo-1524995997946-a1c2e315a42f?w=600&auto=format&fit=crop&q=80",
    "shop": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=600&auto=format&fit=crop&q=80",
    "movies": "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?w=600&auto=format&fit=crop&q=80",
    "students": "https://images.unsplash.com/photo-1523240795612-9a054b0db644?w=600&auto=format&fit=crop&q=80",
    "games": "https://images.unsplash.com/photo-1538481199705-c710c4e965fc?w=600&auto=format&fit=crop&q=80",
    "travel": "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=600&auto=format&fit=crop&q=80",
    "cars": "https://images.unsplash.com/photo-1492144534655-ae79c964c9d7?w=600&auto=format&fit=crop&q=80",
    "courses": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?w=600&auto=format&fit=crop&q=80",
    "restaurant": "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=600&auto=format&fit=crop&q=80",
    "sports": "https://images.unsplash.com/photo-1508098682722-e99c43a406b2?w=600&auto=format&fit=crop&q=80"
}

ITEM_IMAGES = {
    # 1. Книги
    ("books", "Мастер и Маргарита"): "https://images.unsplash.com/photo-1544716278-ca5e3f4abd8c?w=600&auto=format&fit=crop&q=80",
    ("books", "Преступление и наказание"): "https://images.unsplash.com/photo-1476275466078-4007374efbbe?w=600&auto=format&fit=crop&q=80",
    ("books", "1984"): "https://images.unsplash.com/photo-1507842229450-76905959e3e5?w=600&auto=format&fit=crop&q=80",
    ("books", "Властелин колец"): "https://images.unsplash.com/photo-1534447677768-be436bb09401?w=600&auto=format&fit=crop&q=80",
    ("books", "451 градус по Фаренгейту"): "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=600&auto=format&fit=crop&q=80",

    # 2. Магазин
    ("shop", "Ноутбук Pro Developer 16"): "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=600&auto=format&fit=crop&q=80",
    ("shop", "Механическая клавиатура Pastel Fox"): "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=600&auto=format&fit=crop&q=80",
    ("shop", "Беспроводные наушники QuietSound"): "https://images.unsplash.com/photo-1546435770-a3e426bf472b?w=600&auto=format&fit=crop&q=80",
    ("shop", "Эргономичное кресло Ergoflex"): "https://images.unsplash.com/photo-1592078615290-033ee584e267?w=600&auto=format&fit=crop&q=80",
    ("shop", "Смартфон Nova Ultra 5G"): "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?w=600&auto=format&fit=crop&q=80",

    # 3. Фильмы
    ("movies", "Интерстеллар"): "https://images.unsplash.com/photo-1451187580459-43490279c0fa?w=600&auto=format&fit=crop&q=80",
    ("movies", "Начало"): "https://images.unsplash.com/photo-1514565131-fce0801e5785?w=600&auto=format&fit=crop&q=80",
    ("movies", "Унесённые призраками"): "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=600&auto=format&fit=crop&q=80",
    ("movies", "Матрица"): "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=600&auto=format&fit=crop&q=80",
    ("movies", "Темный рыцарь"): "https://images.unsplash.com/photo-1509198397868-475647b2a1e5?w=600&auto=format&fit=crop&q=80",

    # 4. Студенты
    ("students", "Бойко Иван Александрович"): "https://images.unsplash.com/photo-1539571696357-5a69c17a67c6?w=600&auto=format&fit=crop&q=80",
    ("students", "Алексеева Анна Сергеевна"): "https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=600&auto=format&fit=crop&q=80",
    ("students", "Смирнов Дмитрий Павлович"): "https://images.unsplash.com/photo-1507003211169-0a1dd7228f2d?w=600&auto=format&fit=crop&q=80",
    ("students", "Ковалёва Екатерина Андреевна"): "https://images.unsplash.com/photo-1534528741775-53994a69daeb?w=600&auto=format&fit=crop&q=80",
    ("students", "Михайлов Кирилл Игоревич"): "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?w=600&auto=format&fit=crop&q=80",

    # 5. Игры
    ("games", "Ведьмак 3: Дикая Охота"): "https://images.unsplash.com/photo-1518709268805-4e9042af9f23?w=600&auto=format&fit=crop&q=80",
    ("games", "Cyberpunk 2077"): "https://images.unsplash.com/photo-1508739773434-c26b3d09e071?w=600&auto=format&fit=crop&q=80",
    ("games", "Hollow Knight"): "https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=600&auto=format&fit=crop&q=80",
    ("games", "Baldur's Gate 3"): "https://images.unsplash.com/photo-1511512578047-dfb367046420?w=600&auto=format&fit=crop&q=80",
    ("games", "Portal 2"): "https://images.unsplash.com/photo-1618005182384-a83a8bd57fbe?w=600&auto=format&fit=crop&q=80",

    # 6. Туры
    ("travel", "Северное сияние в Мурманске"): "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=600&auto=format&fit=crop&q=80",
    ("travel", "Цветение сакуры в Киото"): "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=600&auto=format&fit=crop&q=80",
    ("travel", "Сокровища Каппадокии"): "https://images.unsplash.com/photo-1527838832700-5059252407fa?w=600&auto=format&fit=crop&q=80",
    ("travel", "Мальдивский релакс"): "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=600&auto=format&fit=crop&q=80",
    ("travel", "Альпийские озёра Швейцарии"): "https://images.unsplash.com/photo-1530122037265-a5f1f91d3b99?w=600&auto=format&fit=crop&q=80",

    # 7. Автомобили
    ("cars", "Porsche 911 Carrera S"): "https://images.unsplash.com/photo-1614162692292-7ac56d7f7f1e?w=600&auto=format&fit=crop&q=80",
    ("cars", "BMW M5 Competition"): "https://images.unsplash.com/photo-1555215695-3004980ad54e?w=600&auto=format&fit=crop&q=80",
    ("cars", "Tesla Model S Plaid"): "https://images.unsplash.com/photo-1560958089-b8a1929cea89?w=600&auto=format&fit=crop&q=80",
    ("cars", "Toyota Land Cruiser 300"): "https://images.unsplash.com/photo-1533473359331-0135ef1b58bf?w=600&auto=format&fit=crop&q=80",
    ("cars", "Audi RS6 Avant"): "https://images.unsplash.com/photo-1603584173870-7f23fdae1b7a?w=600&auto=format&fit=crop&q=80",

    # 8. Курсы
    ("courses", "Python-разработчик: от нуля до Middle"): "https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=600&auto=format&fit=crop&q=80",
    ("courses", "Backend на Flask и SQLAlchemy"): "https://images.unsplash.com/photo-1558494949-ef010cbdcc31?w=600&auto=format&fit=crop&q=80",
    ("courses", "Современный Frontend на Vue 3"): "https://images.unsplash.com/photo-1581291518857-4e27b48ff24e?w=600&auto=format&fit=crop&q=80",
    ("courses", "DevOps и развертывание: Docker, Nginx, CI/CD"): "https://images.unsplash.com/photo-1607799279861-4dd421887fb3?w=600&auto=format&fit=crop&q=80",
    ("courses", "UI/UX Дизайн мобильных и веб-систем"): "https://images.unsplash.com/photo-1581291518633-83b4ebd1d83e?w=600&auto=format&fit=crop&q=80",

    # 9. Ресторан
    ("restaurant", "Фирменный рамен с томлёной грудинкой"): "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=600&auto=format&fit=crop&q=80",
    ("restaurant", "Лосось на гриле со спаржей"): "https://images.unsplash.com/photo-1467003909585-2f8a72700288?w=600&auto=format&fit=crop&q=80",
    ("restaurant", "Пицца Четыре сыра с трюфельным маслом"): "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600&auto=format&fit=crop&q=80",
    ("restaurant", "Фисташковый чизкейк «Сан-Себастьян»"): "https://images.unsplash.com/photo-1533134242443-d4fd215305ad?w=600&auto=format&fit=crop&q=80",
    ("restaurant", "Матча-латте на кокосовом молоке"): "https://images.unsplash.com/photo-1536256263959-770b48d82b0a?w=600&auto=format&fit=crop&q=80",

    # 10. Спорт
    ("sports", "ФК «Зенит»"): "https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=600&auto=format&fit=crop&q=80",
    ("sports", "ХК «СКА»"): "https://images.unsplash.com/photo-1580748141549-71748dbe0bdc?w=600&auto=format&fit=crop&q=80",
    ("sports", "Team Spirit"): "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=600&auto=format&fit=crop&q=80",
    ("sports", "ПБК «ЦСКА»"): "https://images.unsplash.com/photo-1546519638-68e109498ffc?w=600&auto=format&fit=crop&q=80",
    ("sports", "Red Bull Racing"): "https://images.unsplash.com/photo-1568605117036-5fe5e7bab0b7?w=600&auto=format&fit=crop&q=80"
}


def create_fallback_image(path, text, bg_color=(99, 102, 241)):
    """Создаёт стильный градиентный баннер на случай отсутствия сети"""
    img = Image.new("RGB", (600, 400), bg_color)
    draw = ImageDraw.Draw(img)
    # Рисуем рамку и текст
    draw.rectangle([10, 10, 590, 390], outline=(255, 255, 255), width=2)
    draw.text((30, 180), text[:30], fill=(255, 255, 255))
    img.save(path, "JPEG", quality=85)


def download_or_create(url, target_path, fallback_title):
    if os.path.exists(target_path) and os.path.getsize(target_path) > 1000:
        return
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as response:
            with open(target_path, "wb") as f:
                f.write(response.read())
        print(f"Downloaded: {os.path.basename(target_path)}")
    except Exception as e:
        print(f"Fallback for {os.path.basename(target_path)}: {e}")
        create_fallback_image(target_path, fallback_title)


def main():
    # 1. Скачиваем обложки 10 каталогов
    cat_dir = os.path.join(IMG_DIR, "catalogs")
    os.makedirs(cat_dir, exist_ok=True)
    for key, url in CATALOG_COVERS.items():
        path = os.path.join(cat_dir, f"{key}.jpg")
        download_or_create(url, path, key.upper())

    # 2. Скачиваем картинки для всех 50 позиций
    items_dir = os.path.join(IMG_DIR, "items")
    os.makedirs(items_dir, exist_ok=True)
    for (cat_key, title), url in ITEM_IMAGES.items():
        safe_title = "".join(c for c in title if c.isalnum() or c in (" ", "_", "-")).rstrip()
        filename = f"{cat_key}_{safe_title[:25].strip().replace(' ', '_')}.jpg"
        path = os.path.join(items_dir, filename)
        download_or_create(url, path, title)

    print("All images downloaded and prepared!")


if __name__ == "__main__":
    main()
