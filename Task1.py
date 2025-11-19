import logging
import sqlite3
from flask import Flask, request, jsonify, make_response, cli
from functools import wraps

# Вимикаємо системні логи бібліотеки для чистоти консолі
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# Вимикаємо стандартний банер flask
cli.show_server_banner = lambda *x: None

# Ініціалізуємо flask додаток
app = Flask(__name__)
DB_NAME = "shop.db"

# Задаємо налаштування для авторизації (Basic Auth)
USERS = {
    "admin": "secret"
}

# Ініціалізуємо базу даних та створюємо таблицю товарів
def init_db():
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        # Створюємо таблицю items з полями: id, name, price, size
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                size TEXT NOT NULL
            )
        ''')
        conn.commit()
        conn.close()
    except Exception:
        pass

# Запускаємо ініціалізацію БД при старті
init_db()

# Налаштовуємо з'єднання з базою даних
def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

# Створюємо декоратор для перевірки логіна та пароля
def auth_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not (auth.username in USERS and USERS[auth.username] == auth.password):
            return make_response('Login Required', 401, {'WWW-Authenticate': 'Basic realm="Login Required"'})
        return f(*args, **kwargs)
    return decorated

# Додаємо маршрут головної сторінки для перевірки роботи сервера
@app.route('/')
def index():
    return "Server is running."

# Обробляємо GET запит для отримання повного списку товарів
@app.route('/items', methods=['GET'])
@auth_required
def get_items():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM items').fetchall()
    conn.close()
    # Конвертуємо дані з БД у JSON формат
    return jsonify([dict(item) for item in items])

# Обробляємо POST запит для додавання нового товару
@app.route('/items', methods=['POST'])
@auth_required
def create_item():
    if not request.json:
        return jsonify({"error": "No JSON"}), 400
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    # Виконуємо запит на вставку даних (INSERT)
    cursor.execute('INSERT INTO items (name, price, size) VALUES (?, ?, ?)',
                   (data.get('name'), data.get('price'), data.get('size')))
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
    return jsonify({"id": new_id, "message": "Item created"}), 201

# Обробляємо PUT запит для оновлення існуючого товару
@app.route('/items/<int:item_id>', methods=['PUT'])
@auth_required
def update_item(item_id):
    data = request.json
    conn = get_db_connection()
    # Виконуємо запит на оновлення даних (UPDATE)
    conn.execute('UPDATE items SET name = ?, price = ?, size = ? WHERE id = ?',
                 (data.get('name'), data.get('price'), data.get('size'), item_id))
    conn.commit()
    conn.close()
    return jsonify({"message": "Item updated"})

# Обробляємо DELETE запит для видалення товару
@app.route('/items/<int:item_id>', methods=['DELETE'])
@auth_required
def delete_item(item_id):
    conn = get_db_connection()
    # Виконуємо запит на видалення даних (DELETE)
    conn.execute('DELETE FROM items WHERE id = ?', (item_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "Item deleted"})

# Обробляємо GET запит для отримання одного товару за ID
@app.route('/items/<int:item_id>', methods=['GET'])
@auth_required
def get_item(item_id):
    conn = get_db_connection()
    item = conn.execute('SELECT * FROM items WHERE id = ?', (item_id,)).fetchone()
    conn.close()
    if item is None:
        return jsonify({"error": "Not found"}), 404
    return jsonify(dict(item))

if __name__ == '__main__':
    # Виводимо повідомлення про успішний запуск
    print("Server running on port 8000...")
    app.run(port=8000)