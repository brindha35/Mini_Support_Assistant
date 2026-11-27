import sqlite3

def create_database():
    connection = sqlite3.connect("orders.db")

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            status TEXT
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO orders (order_id, status)
        VALUES
        (1042, 'Out for delivery'),
        (1043, 'Shipped'),
        (1044, 'Delivered')
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    create_database()