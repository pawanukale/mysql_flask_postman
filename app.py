from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector


app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="#Pawan3108",
    database="ecommerce"
)


def success(message, data):
    return jsonify({"status": "success", "message": message, "data": data})


def error(status, message):
    return jsonify({"status": status, "message": message})


@app.errorhandler(405)
def method_not_allowed(e):
    return error("not found", "method not allowed"), 405


@app.errorhandler(404)
def not_found(e):
    return error("not found", "endpoint not found"), 404


def api_response(status, message, data=None):
    return jsonify({
        "status": status,
        "message": message,
        "data": data
    })


@app.route('/customers', methods=['GET'])
def customers():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Customers")
        result = cursor.fetchall()
        return success("Customers fetched successfully", result)
    except Exception as e:
        return error("failed", str(e))


@app.route('/customers/<int:customer_id>', methods=['GET'])
def customers_by_id(customer_id):
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM Customers WHERE CustomerID = %s",
            (customer_id,)
        )
        customer = cursor.fetchone()
        if customer:
            return success("Customer fetched successfully", customer)
        else:
            return error("failed", "Customer not found")
    except Exception as e:
        return error("failed", str(e))


# -------------------- CUSTOMER --------------------

@app.route("/create_customer", methods=["POST"])
def create_customer():
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ["first_name", "last_name", "email", "address"]
        missing_fields = [
            field for field in required_fields if not data.get(field)
        ]

        if missing_fields:
            missing = ', '.join(missing_fields)
            return error("failed", f"Required field(s) missing: {missing}")

        cursor = db.cursor()
        query = (
            "INSERT INTO Customers "
            "(FirstName, LastName, Email, Address) "
            "VALUES (%s,%s,%s,%s)"
        )
        cursor.execute(
            query,
            (data["first_name"], data["last_name"],
             data["email"], data["address"])
        )
        db.commit()
        result = {"customer_id": cursor.lastrowid}
        return success("Customer created successfully", result)
    except Exception as e:
        return error("failed", str(e))


@app.route("/get_customers", methods=["GET"])
def get_customers():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Customers")
        return success("Customers fetched successfully", cursor.fetchall())
    except Exception as e:
        return error("failed", str(e))


@app.route("/get_customer/<int:customer_id>", methods=["GET"])
def get_customer(customer_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Customers WHERE CustomerID=%s"
        cursor.execute(query, (customer_id,))
        customer = cursor.fetchone()
        if not customer:
            return error("failed", "Customer not found")
        return success("Customer fetched successfully", customer)
    except Exception as e:
        return error("failed", str(e))


@app.route("/update_customer/<int:customer_id>", methods=["PUT"])
def update_customer(customer_id):
    try:
        data = request.json
        cursor = db.cursor()
        check_query = "SELECT CustomerID FROM Customers WHERE CustomerID=%s"
        cursor.execute(check_query, (customer_id,))
        if not cursor.fetchone():
            return error("failed", "Customer not found")

        update_query = (
            "UPDATE Customers SET FirstName=%s, LastName=%s, "
            "Email=%s, Address=%s WHERE CustomerID=%s"
        )
        cursor.execute(
            update_query,
            (data["first_name"], data["last_name"], data["email"],
             data.get("address"), customer_id)
        )
        db.commit()
        result = {"customer_id": customer_id}
        return success("Customer updated successfully", result)
    except Exception as e:
        return error("failed", str(e))


@app.route("/partial_update_customer/<int:customer_id>", methods=["PATCH"])
def partial_update_customer(customer_id):
    try:
        data = request.json
        fields = []
        values = []

        for key, column in {
            "first_name": "FirstName",
            "last_name": "LastName",
            "email": "Email",
            "address": "Address"
        }.items():
            if key in data:
                fields.append(f"{column}=%s")
                values.append(data[key])

        if not fields:
            return error("failed", "No fields to update")

        values.append(customer_id)
        cursor = db.cursor()
        check_query = "SELECT CustomerID FROM Customers WHERE CustomerID=%s"
        cursor.execute(check_query, (customer_id,))
        if not cursor.fetchone():
            return error("failed", "Customer not found")

        update_query = (
            f"UPDATE Customers SET {', '.join(fields)} "
            "WHERE CustomerID=%s"
        )
        cursor.execute(update_query, tuple(values))
        db.commit()
        result = {"customer_id": customer_id}
        return success("Customer partially updated successfully", result)
    except Exception as e:
        return error("failed", str(e))


@app.route("/delete_customer/<int:customer_id>", methods=["DELETE"])
def delete_customer(customer_id):
    try:
        cursor = db.cursor()
        check_query = "SELECT CustomerID FROM Customers WHERE CustomerID=%s"
        cursor.execute(check_query, (customer_id,))
        if not cursor.fetchone():
            return error("failed", "Customer not found")

        delete_query = "DELETE FROM Customers WHERE CustomerID=%s"
        cursor.execute(delete_query, (customer_id,))
        db.commit()
        result = {"customer_id": customer_id}
        return success("Customer deleted successfully", result)
    except Exception as e:
        return error("failed", str(e))


@app.route("/get_customer_orders/<int:customer_id>", methods=["GET"])
def get_customer_orders(customer_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Orders WHERE CustomerID=%s"
        cursor.execute(query, (customer_id,))
        orders = cursor.fetchall()
        if not orders:
            return error("failed", "Orders not found")
        return success("Customer orders fetched successfully", orders)
    except Exception as e:
        return error("failed", str(e))


@app.route("/get_customer_payments/<int:customer_id>", methods=["GET"])
def get_customer_payments(customer_id):
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.* FROM Payments p
            JOIN Orders o ON p.OrderID = o.OrderID
            WHERE o.CustomerID = %s
        """, (customer_id,))
        payments = cursor.fetchall()
        if not payments:
            return error("failed", "Payments not found")
        return success("Customer payments fetched successfully", payments)
    except Exception as e:
        return error("failed", str(e))

# -------------------- PRODUCT --------------------


@app.route("/create_product", methods=["POST"])
def create_product():
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "INSERT INTO Products "
            "(Name, Description, Price, StockQuantity) "
            "VALUES (%s,%s,%s,%s)"
        )
        cursor.execute(
            query,
            (data["name"], data.get("description"),
             data["price"], data["stock_quantity"])
        )
        db.commit()
        result = {"product_id": cursor.lastrowid}
        return success("Product created successfully", result)
    except Exception as e:
        return error("failed", str(e))


@app.route("/get_products", methods=["GET"])
def get_products():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Products")
        return success("Products fetched successfully", cursor.fetchall())
    except Exception as e:
        return error("failed", str(e))


@app.route("/get_product/<int:product_id>", methods=["GET"])
def get_product(product_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Products WHERE ProductID=%s"
        cursor.execute(query, (product_id,))
        product = cursor.fetchone()
        if not product:
            return error("failed", "Product not found")
        return success("Product fetched successfully", product)
    except Exception as e:
        return error("failed", str(e))


@app.route('/update_product/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "UPDATE Products SET Name=%s, Description=%s, "
            "Price=%s, StockQuantity=%s WHERE ProductID=%s"
        )
        cursor.execute(
            query,
            (data['name'], data.get('description'), data['price'],
             data['stock_quantity'], product_id)
        )
        db.commit()
        result = {"product_id": product_id}
        return api_response("success", "Product updated successfully", result)
    except Exception as e:
        db.rollback()
        return api_response("error", "Failed to update product", str(e))


@app.route('/partial_update_product/<int:product_id>', methods=['PATCH'])
def partial_update_product(product_id):
    try:
        data = request.json
        fields, values = [], []
        for k, v in data.items():
            fields.append(f"{k}=%s")
            values.append(v)
        values.append(product_id)
        cursor = db.cursor()
        cursor.execute(
            f"UPDATE Products SET {', '.join(fields)} WHERE ProductID=%s",
            tuple(values)
        )
        db.commit()
        result = {"product_id": product_id}
        return api_response("success", "Product partially updated", result)
    except Exception as e:
        db.rollback()
        msg = "Failed to partially update product"
        return api_response("error", msg, str(e))


@app.route('/delete_product/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        cursor = db.cursor()
        query = "DELETE FROM Products WHERE ProductID=%s"
        cursor.execute(query, (product_id,))
        db.commit()
        result = {"product_id": product_id}
        msg = "Product deleted successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        return api_response("error", "Failed to delete product", str(e))


@app.route('/update_product_stock/<int:product_id>', methods=['PUT'])
def update_product_stock(product_id):
    try:
        stock = request.json['stock_quantity']
        cursor = db.cursor()
        cursor.execute(
            "UPDATE Products SET StockQuantity=%s WHERE ProductID=%s",
            (stock, product_id)
        )
        db.commit()
        result = {"product_id": product_id}
        return api_response("success", "Product stock updated", result)
    except Exception as e:
        db.rollback()
        msg = "Failed to update product stock"
        return api_response("error", msg, str(e))


@app.route('/update_product_price/<int:product_id>', methods=['PUT'])
def update_product_price(product_id):
    try:
        price = request.json['price']
        cursor = db.cursor()
        cursor.execute(
            "UPDATE Products SET Price=%s WHERE ProductID=%s",
            (price, product_id)
        )
        db.commit()
        result = {"product_id": product_id}
        return api_response("success", "Product price updated", result)
    except Exception as e:
        db.rollback()
        msg = "Failed to update product price"
        return api_response("error", msg, str(e))


@app.route('/create_order', methods=['POST'])
def create_order():
    try:
        data = request.json
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO Orders (CustomerID, TotalAmount) VALUES (%s,%s)",
            (data['customer_id'], data['total_amount'])
        )
        order_id = cursor.lastrowid
        for item in data['items']:
            item_query = (
                "INSERT INTO Order_Items "
                "(OrderID, ProductID, Quantity, Price) "
                "VALUES (%s,%s,%s,%s)"
            )
            cursor.execute(
                item_query,
                (order_id, item['product_id'],
                 item['quantity'], item['price'])
            )
        db.commit()
        result = {"order_id": order_id}
        msg = "Order created successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        return api_response("error", "Failed to create order", str(e))


@app.route('/get_orders', methods=['GET'])
def get_orders():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Orders")
        msg = "Orders fetched successfully"
        return api_response("success", msg, cursor.fetchall())
    except Exception as e:
        return api_response("error", "Failed to fetch orders", str(e))


@app.route('/get_order/<int:order_id>', methods=['GET'])
def get_order(order_id):
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Orders WHERE OrderID=%s", (order_id,))
        order = cursor.fetchone()
        if not order:
            return api_response("error", "Order not found", None)
        order_items_query = "SELECT * FROM Order_Items WHERE OrderID=%s"
        cursor.execute(order_items_query, (order_id,))
        order["items"] = cursor.fetchall()
        return api_response("success", "Order fetched successfully", order)
    except Exception as e:
        return api_response("error", "Failed to fetch order", str(e))


@app.route('/update_order/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    try:
        total = request.json['total_amount']
        cursor = db.cursor()
        cursor.execute(
            "UPDATE Orders SET TotalAmount=%s WHERE OrderID=%s",
            (total, order_id)
        )
        db.commit()
        result = {"order_id": order_id}
        msg = "Order updated successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        return api_response("error", "Failed to update order", str(e))


@app.route('/partial_update_order/<int:order_id>', methods=['PATCH'])
def partial_update_order(order_id):
    try:
        data = request.json
        fields, values = [], []
        for k, v in data.items():
            fields.append(f"{k}=%s")
            values.append(v)
        values.append(order_id)
        cursor = db.cursor()
        cursor.execute(
            f"UPDATE Orders SET {', '.join(fields)} WHERE OrderID=%s",
            tuple(values)
        )
        db.commit()
        result = {"order_id": order_id}
        msg = "Order partially updated"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to partially update order"
        return api_response("error", msg, str(e))


@app.route('/delete_order/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    try:
        cursor = db.cursor()
        query = "DELETE FROM Orders WHERE OrderID=%s"
        cursor.execute(query, (order_id,))
        db.commit()
        result = {"order_id": order_id}
        msg = "Order deleted successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        return api_response("error", "Failed to delete order", str(e))


@app.route('/get_orders_by_customer/<int:customer_id>', methods=['GET'])
def get_orders_by_customer(customer_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Orders WHERE CustomerID=%s"
        cursor.execute(query, (customer_id,))
        msg = "Orders fetched successfully"
        return api_response("success", msg, cursor.fetchall())
    except Exception as e:
        return api_response("error", "Failed to fetch orders", str(e))


@app.route('/get_order_items/<int:order_id>', methods=['GET'])
def get_order_items(order_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Order_Items WHERE OrderID=%s"
        cursor.execute(query, (order_id,))
        msg = "Order items fetched successfully"
        return api_response("success", msg, cursor.fetchall())
    except Exception as e:
        msg = "Failed to fetch order items"
        return api_response("error", msg, str(e))


@app.route('/get_order_item/<int:order_item_id>', methods=['GET'])
def get_order_item(order_item_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Order_Items WHERE OrderItemID=%s"
        cursor.execute(query, (order_item_id,))
        item = cursor.fetchone()
        if not item:
            return api_response("error", "Order item not found", None)
        msg = "Order item fetched successfully"
        return api_response("success", msg, item)
    except Exception as e:
        msg = "Failed to fetch order item"
        return api_response("error", msg, str(e))


@app.route('/create_order_item', methods=['POST'])
def create_order_item():
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "INSERT INTO Order_Items "
            "(OrderID, ProductID, Quantity, Price) "
            "VALUES (%s,%s,%s,%s)"
        )
        cursor.execute(
            query,
            (data['order_id'], data['product_id'],
             data['quantity'], data['price'])
        )
        db.commit()
        result = {"order_item_id": cursor.lastrowid}
        msg = "Order item created successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to create order item"
        return api_response("error", msg, str(e))


@app.route('/update_order_item/<int:order_item_id>', methods=['PUT'])
def update_order_item(order_item_id):
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "UPDATE Order_Items SET ProductID=%s, Quantity=%s, "
            "Price=%s WHERE OrderItemID=%s"
        )
        cursor.execute(
            query,
            (data['product_id'], data['quantity'],
             data['price'], order_item_id)
        )
        db.commit()
        result = {"order_item_id": order_item_id}
        msg = "Order item updated successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to update order item"
        return api_response("error", msg, str(e))


@app.route('/delete_order_item/<int:order_item_id>', methods=['DELETE'])
def delete_order_item(order_item_id):
    try:
        cursor = db.cursor()
        query = "DELETE FROM Order_Items WHERE OrderItemID=%s"
        cursor.execute(query, (order_item_id,))
        db.commit()
        result = {"order_item_id": order_item_id}
        msg = "Order item deleted successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to delete order item"
        return api_response("error", msg, str(e))


@app.route('/add_item_to_order', methods=['POST'])
def add_item_to_order():
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "INSERT INTO Order_Items "
            "(OrderID, ProductID, Quantity, Price) "
            "VALUES (%s,%s,%s,%s)"
        )
        cursor.execute(
            query,
            (data['order_id'], data['product_id'],
             data['quantity'], data['price'])
        )
        db.commit()
        result = {"order_item_id": cursor.lastrowid}
        return api_response("success", "Item added to order", result)
    except Exception as e:
        db.rollback()
        msg = "Failed to add item to order"
        return api_response("error", msg, str(e))


@app.route('/remove_item_from_order/<int:order_item_id>',
           methods=['DELETE'])
def remove_item_from_order(order_item_id):
    try:
        cursor = db.cursor()
        query = "DELETE FROM Order_Items WHERE OrderItemID=%s"
        cursor.execute(query, (order_item_id,))
        db.commit()
        result = {"order_item_id": order_item_id}
        msg = "Item removed from order"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to remove item from order"
        return api_response("error", msg, str(e))


@app.route('/create_payment', methods=['POST'])
def create_payment():
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "INSERT INTO Payments "
            "(OrderID, PaymentMethod, Status) "
            "VALUES (%s,%s,%s)"
        )
        cursor.execute(
            query,
            (data['order_id'], data['payment_method'], data['status'])
        )
        db.commit()
        result = {"payment_id": cursor.lastrowid}
        msg = "Payment created successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to create payment"
        return api_response("error", msg, str(e))


@app.route('/get_payments', methods=['GET'])
def get_payments():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Payments")
        msg = "Payments fetched successfully"
        return api_response("success", msg, cursor.fetchall())
    except Exception as e:
        msg = "Failed to fetch payments"
        return api_response("error", msg, str(e))


@app.route('/get_payment/<int:payment_id>', methods=['GET'])
def get_payment(payment_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Payments WHERE PaymentID=%s"
        cursor.execute(query, (payment_id,))
        payment = cursor.fetchone()
        if not payment:
            return api_response("error", "Payment not found", None)
        msg = "Payment fetched successfully"
        return api_response("success", msg, payment)
    except Exception as e:
        msg = "Failed to fetch payment"
        return api_response("error", msg, str(e))


@app.route('/update_payment/<int:payment_id>', methods=['PUT'])
def update_payment(payment_id):
    try:
        data = request.json
        cursor = db.cursor()
        query = (
            "UPDATE Payments SET PaymentMethod=%s, Status=%s "
            "WHERE PaymentID=%s"
        )
        cursor.execute(
            query,
            (data['payment_method'], data['status'], payment_id)
        )
        db.commit()
        result = {"payment_id": payment_id}
        msg = "Payment updated successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to update payment"
        return api_response("error", msg, str(e))


@app.route('/delete_payment/<int:payment_id>', methods=['DELETE'])
def delete_payment(payment_id):
    try:
        cursor = db.cursor()
        query = "DELETE FROM Payments WHERE PaymentID=%s"
        cursor.execute(query, (payment_id,))
        db.commit()
        result = {"payment_id": payment_id}
        msg = "Payment deleted successfully"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to delete payment"
        return api_response("error", msg, str(e))


@app.route('/get_order_payment/<int:order_id>', methods=['GET'])
def get_order_payment(order_id):
    try:
        cursor = db.cursor(dictionary=True)
        query = "SELECT * FROM Payments WHERE OrderID=%s"
        cursor.execute(query, (order_id,))
        payment = cursor.fetchone()
        if not payment:
            msg = "Payment not found for this order"
            return api_response("error", msg, None)
        msg = "Payment fetched successfully"
        return api_response("success", msg, payment)
    except Exception as e:
        msg = "Failed to fetch order payment"
        return api_response("error", msg, str(e))


@app.route('/update_payment_status/<int:payment_id>', methods=['PUT'])
def update_payment_status(payment_id):
    try:
        status = request.json['status']
        cursor = db.cursor()
        query = "UPDATE Payments SET Status=%s WHERE PaymentID=%s"
        cursor.execute(query, (status, payment_id))
        db.commit()
        result = {"payment_id": payment_id}
        msg = "Payment status updated"
        return api_response("success", msg, result)
    except Exception as e:
        db.rollback()
        msg = "Failed to update payment status"
        return api_response("error", msg, str(e))


@app.route('/get_sales_report', methods=['GET'])
def get_sales_report():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                DATE(o.OrderDate) AS order_date,
                COUNT(o.OrderID) AS total_orders,
                SUM(o.TotalAmount) AS total_sales
            FROM Orders o
            GROUP BY DATE(o.OrderDate)
            ORDER BY order_date DESC
        """)
        msg = "Sales report generated"
        return api_response("success", msg, cursor.fetchall())
    except Exception as e:
        msg = "Failed to generate sales report"
        return api_response("error", msg, str(e))


@app.route('/get_revenue_report', methods=['GET'])
def get_revenue_report():
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                SUM(TotalAmount) AS total_revenue
            FROM Orders
        """)
        msg = "Revenue report generated"
        return api_response("success", msg, cursor.fetchone())
    except Exception as e:
        msg = "Failed to generate revenue report"
        return api_response("error", msg, str(e))


@app.route('/get_dashboard_summary', methods=['GET'])
def get_dashboard_summary():
    try:
        cursor = db.cursor(dictionary=True)

        query = "SELECT COUNT(*) AS total_customers FROM Customers"
        cursor.execute(query)
        customers = cursor.fetchone()

        cursor.execute("SELECT COUNT(*) AS total_orders FROM Orders")
        orders = cursor.fetchone()

        query = "SELECT COUNT(*) AS total_products FROM Products"
        cursor.execute(query)
        products = cursor.fetchone()

        query = "SELECT SUM(TotalAmount) AS total_revenue FROM Orders"
        cursor.execute(query)
        revenue = cursor.fetchone()

        return api_response(
            "success",
            "Dashboard summary fetched",
            {
                "total_customers": customers["total_customers"],
                "total_orders": orders["total_orders"],
                "total_products": products["total_products"],
                "total_revenue": revenue["total_revenue"]
            }
        )
    except Exception as e:
        msg = "Failed to fetch dashboard summary"
        return api_response("error", msg, str(e))


if __name__ == '__main__':
    app.run(debug=True)
