from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)


def get_db():
    conn = sqlite3.connect("database.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        role TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS menu (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER,
        item TEXT,
        price INTEGER
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        restaurant_id INTEGER,
        status TEXT
    )
    """)

    db.commit()
    db.close()

create_tables()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/admin")
def admin_page():
    return render_template("admin.html")


@app.route("/user")
def user_page():
    return render_template("user.html")


@app.route("/restaurant")
def restaurant_page():
    return render_template("restaurant.html")

@app.route("/admin/add-restaurant", methods=["POST"])
def add_restaurant():
    data = request.json

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO restaurants (name) VALUES (?)",
        (data["name"],)
    )

    db.commit()
    db.close()
    return jsonify({"message": "Restaurant added successfully"})


@app.route("/restaurants", methods=["GET"])
def view_restaurants():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM restaurants")
    data = [dict(row) for row in cursor.fetchall()]

    db.close()
    return jsonify(data)


@app.route("/restaurant/add-menu", methods=["POST"])
def add_menu():
    data = request.json

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO menu (restaurant_id, item, price) VALUES (?, ?, ?)",
        (data["restaurant_id"], data["item"], data["price"])
    )

    db.commit()
    db.close()
    return jsonify({"message": "Menu item added"})


@app.route("/menu/<int:restaurant_id>", methods=["GET"])
def view_menu(restaurant_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "SELECT item, price FROM menu WHERE restaurant_id=?",
        (restaurant_id,)
    )

    data = [dict(row) for row in cursor.fetchall()]
    db.close()
    return jsonify(data)


@app.route("/order", methods=["POST"])
def place_order():
    data = request.json

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO orders (user_id, restaurant_id, status) VALUES (?, ?, ?)",
        (data["user_id"], data["restaurant_id"], "Placed")
    )

    db.commit()
    db.close()
    return jsonify({"message": "Order placed successfully"})


@app.route("/order/<int:order_id>/status", methods=["PUT"])
def update_status(order_id):
    data = request.json
    allowed_status = ["Accepted", "Preparing", "Delivered"]

    if data["status"] not in allowed_status:
        return jsonify({"message": "Invalid status"}), 400

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE orders SET status=? WHERE id=?",
        (data["status"], order_id)
    )

    db.commit()
    db.close()
    return jsonify({"message": "Order status updated"})


@app.route("/order/<int:order_id>/cancel", methods=["PUT"])
def cancel_order(order_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT status FROM orders WHERE id=?", (order_id,))
    result = cursor.fetchone()

    if result is None:
        db.close()
        return jsonify({"message": "Order not found"}), 404

    if result["status"] == "Placed":
        cursor.execute(
            "UPDATE orders SET status='Cancelled' WHERE id=?",
            (order_id,)
        )
        db.commit()
        db.close()
        return jsonify({"message": "Order cancelled successfully"})

    db.close()
    return jsonify({"message": "Cannot cancel order now"})


@app.route("/admin/orders", methods=["GET"])
def admin_orders():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM orders")
    data = [dict(row) for row in cursor.fetchall()]

    db.close()
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)
