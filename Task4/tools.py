
import sqlite3
from pathlib import Path

customers = {
    1: {"name": "Arun", "plan": "Basic"},
    2: {"name": "Divya", "plan": "Premium"},
    3: {"name": "Karthik", "plan": "Standard"}
}


def get_customer(customer_id: int):
    customer = customers.get(customer_id)

    if customer:
        return customer

    return {"error": "Customer not found"}


def get_order_status(order_id: int):
    db_path = (
        Path(__file__).resolve().parent.parent
        / "Task3"
        / "orders.db"
    )

    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute(
        "SELECT status FROM orders WHERE order_id = ?",
        (order_id,)
    )

    result = cursor.fetchone()
    connection.close()

    if result:
        return {
            "order_id": order_id,
            "status": result[0]
        }

    return {"error": "Order not found"}
