import json
import glob
import os

SECTIONS = ["result", "error", "captcha", "hidden_captcha", "tilda"]

# Загружаем уже существующую базу (если есть)
if os.path.exists("all_results.json"):
    with open("all_results.json", "r", encoding="utf-8") as f:
        all_data = json.load(f)
    print("📂 Загружена существующая база all_results.json")
else:
    all_data = {section: {} for section in SECTIONS}
    print("🆕 Создана новая база all_results.json")

# Берём все файлы result*v2.json (или можно изменить шаблон на result*.json)
for filename in glob.glob("result3v2.json"):
    print(f"📂 Обрабатываю: {filename}")
    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        for section in SECTIONS:
            if section in data:
                for key, value in data[section].items():
                    # Добавляем новые записи, не затирая старые
                    if key not in all_data[section]:
                        all_data[section][key] = value
    except Exception as e:
        print(f"⚠️ Ошибка при чтении {filename}: {e}")

# Сохраняем обновлённую базу
with open("all_results.json", "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=4)

print("✅ База обновлена!")
for section in SECTIONS:
    print(f"   {section}: {len(all_data[section])} уникальных записей")
