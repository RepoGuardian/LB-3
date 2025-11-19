import requests
import json

# Задаємо кольори для консолі
GREEN = '\033[92m'
RED = '\033[91m'
RESET = '\033[0m'

BASE_URL = 'http://127.0.0.1:8000/items'
AUTH = ('admin', 'secret')


# Функція виводу: Тільки заголовок і JSON
def print_result(title, response):
    # Визначаємо колір заголовка: Зелений - успіх, Червоний - помилка
    if response.status_code in [200, 201]:
        color = GREEN
    else:
        color = RED

    # Виводимо заголовок (наприклад, "POST /items") відповідним кольором
    print(f"\n{color}{title}{RESET}")

    # Виводимо тіло відповіді (JSON)
    try:
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        pass


# 1. Додавання товару
new_item = {"name": "New Coffee", "price": 100, "size": "Small"}
res = requests.post(BASE_URL, json=new_item, auth=AUTH)
print_result("POST /items", res)

# Отримання ID для подальших запитів
try:
    item_id = res.json()['id']
except:
    item_id = 1

# 2. Зчитування каталогу
res = requests.get(BASE_URL, auth=AUTH)
print_result("GET /items", res)

# 3. Оновлення товару
upd_item = {"name": "Updated Coffee", "price": 200, "size": "Large"}
res = requests.put(f"{BASE_URL}/{item_id}", json=upd_item, auth=AUTH)
print_result(f"PUT /items/{item_id}", res)

# 4. Видалення товару
res = requests.delete(f"{BASE_URL}/{item_id}", auth=AUTH)
print_result(f"DELETE /items/{item_id}", res)

# 5. Перевірка видалення
res = requests.get(BASE_URL, auth=AUTH)
print_result("GET /items (Check)", res)