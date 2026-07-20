# Database Schema Reference: `retail_agent_assignment`

This reference maps the MySQL database structure for the Retail Agent.

---

## 1. Table: `stores`
Contains retail location details.
- `store_id` (VARCHAR(20), Primary Key): Unique store identifier (e.g., 'ST-001').
- `store_name` (VARCHAR(100)): Name of the store (e.g., 'Delhi Superstore').
- `region` (VARCHAR(50)): Geographical area (e.g., 'North', 'South', 'West', 'East').
- `city` (VARCHAR(50)): City location.
- `store_type` (VARCHAR(50)): Format of the store (e.g., 'Supermarket', 'Express').

---

## 2. Table: `products`
Master catalog of available inventory.
- `product_id` (VARCHAR(20), Primary Key): Product code (e.g., 'P-001').
- `product_name` (VARCHAR(100)): Descriptive name.
- `category` (VARCHAR(50)): High-level classification (e.g., 'Beverages').
- `sub_category` (VARCHAR(50)): Specific classification (e.g., 'Tea').
- `base_price` (DECIMAL(10, 2)): Standard selling price per unit.

---

## 3. Table: `customers`
Customer profile directory.
- `customer_id` (VARCHAR(20), Primary Key): Unique customer identifier (e.g., 'C-0001').
- `customer_segment` (VARCHAR(50)): Profile category (e.g., 'Regular', 'VIP', 'Corporate').
- `signup_date` (DATE): Date registered (YYYY-MM-DD).
- `preferred_channel` (VARCHAR(50)): Preferred shopping platform (e.g., 'Mobile App', 'In-Store', 'Website').
- `city` (VARCHAR(50)): Residence city.

---

## 4. Table: `sales_transactions`
Primary transaction register.
- `order_id` (VARCHAR(20), Primary Key): Unique invoice code (e.g., 'O-00001').
- `order_date` (DATE): Transaction date (YYYY-MM-DD).
- `store_id` (VARCHAR(20), Foreign Key -> `stores.store_id`): Fulfilling store.
- `product_id` (VARCHAR(20), Foreign Key -> `products.product_id`): Item purchased.
- `customer_id` (VARCHAR(20), Foreign Key -> `customers.customer_id`): Buyer profile ID.
- `sales_channel` (VARCHAR(50)): Purchase channel (e.g., 'Online', 'In-Store').
- `units_sold` (INT): Quantity purchased.
- `unit_price` (DECIMAL(10, 2)): Transaction unit price.
- `discount_pct` (DECIMAL(5, 2)): Applied discount percentage (0 to 100).
- `payment_status` (VARCHAR(50)): Status (e.g., 'Paid', 'Pending', 'Failed').
- `delivery_status` (VARCHAR(50)): Status (e.g., 'Processing', 'Delivered', 'Cancelled').

---

## 5. Table: `returns`
Product return logs.
- `return_id` (VARCHAR(20), Primary Key): Unique return log ID (e.g., 'R-0001').
- `order_id` (VARCHAR(20), Foreign Key -> `sales_transactions.order_id`): Reference order ID.
- `return_date` (DATE): Date of return (YYYY-MM-DD).
- `return_reason` (VARCHAR(150)): Explanation (e.g., 'Customer Changed Mind', 'Damaged Item').

---

## Key SQL Formulas
- **Net Revenue**: `SUM(units_sold * unit_price * (1 - discount_pct / 100))`