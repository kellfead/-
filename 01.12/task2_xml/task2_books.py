from pathlib import Path
from lxml import etree

XML_PATH = Path(__file__).parent / "books.xml"


def load_books_tree(path: Path = XML_PATH) -> etree._ElementTree:
    # 1. Прочитать XML-файл с помощью lxml
    parser = etree.XMLParser(remove_blank_text=True)
    return etree.parse(str(path), parser)


def save_books_tree(tree: etree._ElementTree, path: Path = XML_PATH) -> None:
    # 6. Сохранить изменения в XML-файл
    tree.write(str(path), encoding="utf-8", xml_declaration=True, pretty_print=True)


def print_all_titles(root: etree._Element) -> None:
    # 2. Вывести названия всех книг
    print("=== Названия всех книг ===")
    for book in root.findall("book"):
        book_id = book.get("id")
        title = book.findtext("title", default="")
        print(f"[ID={book_id}] {title}")


def find_expensive_books(root: etree._Element, min_price: float = 1000.0) -> list[etree._Element]:
    # 3. Найти книги дороже 1000 рублей
    expensive = []
    print(f"\n=== Книги дороже {min_price:g} рублей ===")
    for book in root.findall("book"):
        price_text = book.findtext("price", default="0")
        price = float(price_text)
        if price > min_price:
            expensive.append(book)
            title = book.findtext("title", default="")
            author = book.findtext("author", default="")
            print(f"ID={book.get('id')} | {title} — {author} ({price:g} руб.)")
    return expensive


def find_book_by_id(root: etree._Element, book_id: str) -> etree._Element | None:
    # 4. Найти книгу по ID
    book = root.find(f"./book[@id='{book_id}']")
    print(f"\n=== Поиск книги по ID={book_id} ===")
    if book is None:
        print(f"Книга с ID={book_id} не найдена.")
        return None
    title = book.findtext("title", default="")
    author = book.findtext("author", default="")
    year = book.findtext("year", default="")
    price = book.findtext("price", default="")
    print(f"ID={book.get('id')} | Название: {title} | Автор: {author} | Год: {year} | Цена: {price} руб.")
    return book


def add_book(
    root: etree._Element,
    book_id: str,
    title: str,
    author: str,
    year: int,
    price: float,
) -> etree._Element:
    # 5. Добавить новую книгу (ID в качестве атрибута)
    book_el = etree.SubElement(root, "book", id=str(book_id))
    etree.SubElement(book_el, "title").text = title
    etree.SubElement(book_el, "author").text = author
    etree.SubElement(book_el, "year").text = str(year)
    etree.SubElement(book_el, "price").text = f"{price:g}"
    print(f"\nДобавлена новая книга: [ID={book_id}] {title} ({price:g} руб.)")
    return book_el


def main() -> None:
    tree = load_books_tree()
    root = tree.getroot()

    print_all_titles(root)
    find_expensive_books(root, min_price=1000)
    find_book_by_id(root, "2")

    existing_ids = [int(b.get("id")) for b in root.findall("book") if b.get("id") and b.get("id").isdigit()]
    next_id = str(max(existing_ids, default=0) + 1)

    add_book(
        root=root,
        book_id=next_id,
        title="Fluent Python",
        author="Лучано Рамальо",
        year=2022,
        price=2150,
    )
    save_books_tree(tree)
    print("\nИзменения сохранены в books.xml.")


if __name__ == "__main__":
    main()
