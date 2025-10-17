import re
import json

# Путь к лог-файлу
log_file = "sms_sites_log.txt"

# Путь к JSON, который будет создан
output_file = "parsed_log.json"

# Словарь для хранения ссылок по категориям
categories = {
    "SMS_FORM": [],
    "NO_SMS_FORM": [],
    "ERROR": [],
    "CAPTCHA": []
}

# Регулярка для парсинга строк вида [CATEGORY] ссылка
pattern = re.compile(r"\[(.+?)\]\s+(https?://\S+)")

with open(log_file, "r", encoding="utf-8") as f:
    for line in f:
        match = pattern.search(line)
        if match:
            category, url = match.groups()
            category = category.replace(" ", "_").upper()
            if category == "SKIP":
                continue  # пропускаем
            if category in categories:
                categories[category].append(url)

# Сохраняем в JSON
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(categories, f, ensure_ascii=False, indent=4)

print(f"Готово! JSON сохранён в {output_file}")
