import json

TEXT_FILE = "logs2.txt"
ALL_FILE = "all_results.json"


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
    # читаем домены из файла
    with open(TEXT_FILE, "r", encoding="utf-8") as f:
        domains = [line.strip().lower() for line in f if line.strip()]

    all_results = load_json(ALL_FILE)
    before = len(all_results["result"])

    added = 0
    for dom in domains:
        if dom not in all_results["result"]:
            all_results["result"][dom] = f"https://{dom}"
            added += 1

    save_json(ALL_FILE, all_results)

    print(f"✅ Добавлено новых доменов: {added}")
    print(f"📁 Всего теперь в базе: {len(all_results['result'])}")
    print(f"💾 Обновлён файл: {ALL_FILE}")


if __name__ == "__main__":
    main()
