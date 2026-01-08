# Customer Management System

A full-stack e-commerce application featuring RESTful API, MySQL database, and responsive web interface with complete CRUD operations for managing customers, products, orders, and payments.

## 🚀 Tech Stack

- **Backend**: Flask (Python)
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript
- **API Testing**: Postman
- **Additional**: Flask-CORS, MySQL Connector

## 📦 Quick Start

### Installation
```bash
# Install dependencies
pip install flask flask-cors mysql-connector-python

# Create MySQL database
mysql -u root -p
CREATE DATABASE ecommerce;

# Update credentials in app.py
# Run application
python app.py
```

Server runs at `http://127.0.0.1:5000`

## 🗂️ Project Structure

```
├── app.py                      # Flask REST API (50+ endpoints)
├── customer_management.html    # Full CRUD interface
├── page.html                   # Customer creation form
└── README.md
```

## 📊 Database Schema

```sql
-- Customers, Products, Orders, Order_Items, Payments tables
-- Full schema with relationships and constraints
```

Core tables: **Customers** | **Products** | **Orders** | **Order_Items** | **Payments**

## 🔌 Key API Endpoints

### Customer Operations
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/create_customer` | Create new customer |
| GET | `/get_customers` | Retrieve all customers |
| GET | `/get_customer/<id>` | Get single customer |
| PUT | `/update_customer/<id>` | Full update |
| PATCH | `/partial_update_customer/<id>` | Partial update |
| DELETE | `/delete_customer/<id>` | Delete customer |

### Product Operations
- CRUD operations: Create, Read, Update, Delete
- Stock management: `/update_product_stock/<id>`
- Price updates: `/update_product_price/<id>`

### Order & Payment Management
- Create orders with items
- Payment tracking with multiple methods
- Order-customer relationships
- Payment status management

### Analytics
- `/get_sales_report` - Daily sales statistics
- `/get_revenue_report` - Total revenue
- `/get_dashboard_summary` - Complete overview

## 🧪 Testing with Postman

**Example Request** - Create Customer:
```json
POST http://127.0.0.1:5000/create_customer
Content-Type: application/json

{
    "first_name": "John",
    "last_name": "Doe",
    "email": "john@example.com",
    "address": "123 Main St"
}
```

**Response**:
```json
{
    "status": "success",
    "message": "Customer created successfully",
    "data": {"customer_id": 1}
}
```

## 🌐 Web Interface

- **customer_management.html**: Complete CRUD interface with modal forms
- **page.html**: Simple customer creation with real-time validation
- Responsive design with gradient UI
- Auto-refresh on data changes

## ⚡ Features

✅ Complete CRUD for all entities  
✅ RESTful API architecture  
✅ Prepared statements (SQL injection protection)  
✅ CORS enabled for cross-origin requests  
✅ Error handling with consistent responses  
✅ Relationship management between entities  
✅ Real-time web interface updates  

## 🔐 Security Notes

⚠️ **Development Setup** - For production:
- Use environment variables for credentials
- Implement authentication/authorization
- Enable HTTPS
- Add rate limiting
- Input validation & sanitization

## 🛠️ Troubleshooting

**Database Connection Error**: Verify MySQL is running and credentials are correct  
**CORS Error**: Ensure Flask server is running on correct port  
**Module Error**: Run `pip install -r requirements.txt`

## 📖 Usage

1. Start Flask server: `python app.py`
2. Open `customer_management.html` in browser
3. Use interface or test via Postman
4. View real-time updates across all operations

---

**Version**: 1.0 | **Updated**: January 2026
