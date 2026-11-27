
import sqlite3



customers = {
    1: {"name": "Arun", "plan": "Basic"},
    2: {"name": "Divya", "plan": "Premium"},
    3: {"name": "Karthik", "plan": "Standard"}
}



def get_customer(customer_id: int):

    customer = customers.get(customer_id)

    if customer is None:
        return {"error": "Customer not found"}

    return customer



def get_order_status(order_id: int):

    connection = sqlite3.connect("orders.db")
    cursor = connection.cursor()

    cursor.execute(
        "SELECT status FROM orders WHERE order_id = ?",
        (order_id,)
    )

    result = cursor.fetchone()
    connection.close()

    if result is None:
        return {"error": "Order not found"}

    return {
        "order_id": order_id,
        "status": result[0]
    }
