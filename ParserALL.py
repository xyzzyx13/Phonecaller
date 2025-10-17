from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
import time
import json
import os
from urllib.parse import urlparse, quote_plus

# Города для проверки
CITIES = [
    "Москва",
    "Санкт-Петербург",
    "Ростов-на-Дону",
    "Казань",
    "Новосибирск",
    "Владивосток"
]

QUERY = "банкротство+физических+лиц+услуги{}"
BASE_URL = "https://www.google.com/search?q={query}&start={start}"

ALL_FILE = "all_results.json"  # Общая база
LOG_FILE = "logs2.txt"

# === вспомогательные функции ===
def log(message):
    print(message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(message + "\n")

def domain(url: str) -> str:
    """Возвращаем домен без www"""
    try:
        netloc = urlparse(url).netloc.lower()
        return netloc.replace("www.", "")
    except:
        return url

def load_json(filename):
    if not os.path.exists(filename):
        # создаём структуру под все категории
        return {"result": {}, "tilda": {}, "captcha": {}, "hidden_captcha": {}, "error": {}}
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# === функции парсинга Google ===
def get_links(driver, city, page):
    query = quote_plus(QUERY.format(city))
    url = BASE_URL.format(query=query, start=page * 10)

    try:
        driver.get(url)
        time.sleep(2)
    except Exception as e:
        log(f"[TIMEOUT] Не удалось загрузить Google page {page+1} ({city}) -> {e}")
        return []

    links = []
    elements = driver.find_elements(By.CSS_SELECTOR, "a")
    for e in elements:
        href = e.get_attribute("href")
        if href and href.startswith("http"):
            if "google.com" not in href and not href.startswith("https://webcache"):
                links.append(href)
    return list(set(links))

def detect_captcha(driver):
    try:
        if driver.find_elements(By.CLASS_NAME, "g-recaptcha"):
            return "captcha"
        if driver.find_elements(By.CSS_SELECTOR, "iframe[src*='recaptcha']"):
            return "captcha"
        if driver.find_elements(By.CSS_SELECTOR, "script[src*='recaptcha/api.js?render=']"):
            return "hidden_captcha"
    except:
        pass
    return None

def check_site(driver, url, results, save_html=False, folder="raw_html"):
    dom = domain(url)
    if any(dom in results[cat] for cat in results):
        log(f"[SKIP] {url} (домен уже проверен)")
        return

    try:
        driver.get(url)
        time.sleep(2)

        # сохраняем HTML при необходимости
        if save_html:
            os.makedirs(folder, exist_ok=True)
            safe_name = dom.replace(".", "_")
            filename = os.path.join(folder, safe_name[:80] + ".html")
            with open(filename, "w", encoding="utf-8") as f:
                f.write(driver.page_source)

        # проверка капчи
        captcha_type = detect_captcha(driver)
        if captcha_type == "captcha":
            results["captcha"][dom] = url
            log(f"[CAPTCHA] {url}")
            return
        elif captcha_type == "hidden_captcha":
            results["hidden_captcha"][dom] = url
            log(f"[HIDDEN CAPTCHA] {url}")
            return

        # проверка Tilda
        text = driver.page_source.lower()
        if "tildacdn" in text or "tilda.ws" in text:
            results["tilda"][dom] = url
            log(f"[TILDA] {url}")
            return

        results["result"][dom] = url
        log(f"[OK] {url}")

    except Exception as e:
        results["error"][dom] = f"{url} -> {e}"
        log(f"[ERROR] {url} -> {e}")

# === основной процесс ===
def main():
    # очищаем старый лог
    if os.path.exists(LOG_FILE):
        os.remove(LOG_FILE)

    options = Options()
    options.headless = False  # показываем браузер
    driver = webdriver.Firefox(options=options)
    driver.set_page_load_timeout(15)

    # создаём пустой словарь для текущей категории
    results = {"result": {}, "tilda": {}, "captcha": {}, "hidden_captcha": {}, "error": {}}

    for i, city in enumerate(CITIES):
        log(f"\n===== ГОРОД: {city} =====")
        query = quote_plus(QUERY.format(city))

        try:
            driver.get(BASE_URL.format(query=query, start=0))
        except Exception as e:
            log(f"[TIMEOUT] Google стартовая страница ({city}) -> {e}")
            continue

        if i == 0:
            input(f"⏳ Пройди капчу (если есть) в браузере для '{city}', потом ENTER здесь...")
        else:
            log("⏳ Ждём 10 секунд перед обработкой...")
            time.sleep(10)

        for page in range(0, 10):  # страницы Google
            log(f"\n--- {city} | PAGE {page+1} ---")
            links = get_links(driver, city, page)
            for link in links:
                check_site(driver, link, results, save_html=False)

    driver.quit()

    # создаём файл категории
    CATEGORY_FILE = "category11.json"
    save_json(CATEGORY_FILE, results)
    log(f"\n💾 Сохранён файл категории: {CATEGORY_FILE}")

    # загружаем общую базу
    all_results = load_json(ALL_FILE)

    # фильтруем уникальные для каждой категории
    for category in results:
        unique = {dom: url for dom, url in results[category].items() if dom not in all_results[category]}
        results[category] = unique
        # добавляем уникальные в общую базу
        all_results[category].update(unique)

    # сохраняем уникальные результаты категории
    save_json(CATEGORY_FILE, results)
    log(f"✅ Файл категории обновлён только уникальными сайтами")

    # сохраняем обновлённую общую базу
    save_json(ALL_FILE, all_results)
    log(f"📂 Общая база обновлена: {ALL_FILE}")

    # финальный лог
    log("\n\n===== ИТОГ =====")
    for category, data in results.items():
        log(f"\n### {category.upper()} ({len(data)}) ###")
        for url in data.values():
            log(url)

if __name__ == "__main__":
    main()
