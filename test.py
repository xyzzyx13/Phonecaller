import json

BASE_FILE = "copy.json"      # общая база
CATEGORY_FILE = "result3v2.json"    # файл, который хотим очистить

def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {"captcha": {}, "hidden_captcha": {}, "tilda": {}, "result": {}, "error": {}}

def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def main():
    base = load_json(BASE_FILE)
    category = load_json(CATEGORY_FILE)

    # создаём "чистый" словарь
    filtered = {}
    removed_count = 0

    for key in category:
        filtered[key] = {}
        for dom, url in category[key].items():
            if dom not in base.get(key, {}):  # если домена нет в базе → оставляем
                filtered[key][dom] = url
            else:
                removed_count += 1

    save_json(CATEGORY_FILE, filtered)

    print(f"✅ Файл {CATEGORY_FILE} очищен от повторов.")
    print(f"❌ Удалено повторов: {removed_count}")
    print(f"✅ Осталось уникальных: {sum(len(v) for v in filtered.values())}")

if __name__ == "__main__":
    main()
