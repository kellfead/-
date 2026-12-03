import json
from pathlib import Path
from lxml import etree

JSON_PATH = Path(__file__).parent / "products.json"
XML_OUTPUT_PATH = Path(__file__).parent / "products.xml"


def load_products_from_json(json_path: Path = JSON_PATH) -> list[dict]:
    # 1. Читает список товаров из JSON-файла
    with json_path.open("r", encoding="utf-8") as file:
        data = json.load(file)
    if isinstance(data, dict) and "products" in data:
        return data["products"]
    return data


def convert_products_to_xml(products: list[dict], xml_path: Path = XML_OUTPUT_PATH) -> etree._ElementTree:
    # 2. Создаёт XML-документ
    # 3. Переносит информацию о товарах в XML
    # 4. Сохраняет результат в файл products.xml
    root = etree.Element("products")

    for item in products:
        product_el = etree.SubElement(root, "product")
        etree.SubElement(product_el, "id").text = str(item["id"])
        etree.SubElement(product_el, "name").text = str(item["name"])
        etree.SubElement(product_el, "price").text = str(item["price"])
        etree.SubElement(product_el, "category").text = str(item["category"])

    tree = etree.ElementTree(root)
    tree.write(str(xml_path), encoding="utf-8", xml_declaration=True, pretty_print=True)
    return tree


def main() -> None:
    products = load_products_from_json()
    convert_products_to_xml(products)
    print(f"Файл {XML_OUTPUT_PATH.name} успешно сформирован из {JSON_PATH.name} ({len(products)} товаров).")


if __name__ == "__main__":
    main()
