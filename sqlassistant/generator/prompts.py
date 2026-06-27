"""
Prompt Engineering module.
Builds optimized prompts for the LLM to generate accurate SQL.
"""

# Full database schema for the prompt
DB_SCHEMA = """
Database: CompanyDB (MySQL)

Tables and Columns:

1. Customers
   - customer_id (INT, PRIMARY KEY, AUTO_INCREMENT)
   - name (VARCHAR 100) — full name of the customer
   - city (VARCHAR 100) — city where customer lives
   - age (INT) — age of the customer
   - email (VARCHAR 150) — unique email address

2. Orders
   - order_id (INT, PRIMARY KEY, AUTO_INCREMENT)
   - customer_id (INT, FOREIGN KEY → Customers.customer_id)
   - product_id (INT, FOREIGN KEY → Products.product_id)
   - amount (DECIMAL 10,2) — total amount of the order in INR (₹)
   - order_date (DATE) — date the order was placed

3. Products
   - product_id (INT, PRIMARY KEY, AUTO_INCREMENT)
   - product_name (VARCHAR 150)
   - category (VARCHAR 100) — e.g. Electronics, Accessories, Furniture
   - price (DECIMAL 10,2) — price in INR (₹)

4. Employees
   - employee_id (INT, PRIMARY KEY, AUTO_INCREMENT)
   - name (VARCHAR 100) — full name
   - department (VARCHAR 100) — e.g. Engineering, HR, Finance, Marketing, Sales
   - salary (DECIMAL 10,2) — monthly salary in INR (₹)
   - hire_date (DATE) — date the employee was hired

Relationships:
- Orders.customer_id → Customers.customer_id
- Orders.product_id → Products.product_id
"""


def build_sql_prompt(user_question: str) -> str:
    """
    Builds the prompt to send to the LLM for SQL generation.
    Uses few-shot examples and strict formatting instructions.
    """
    return f"""You are an expert MySQL database engineer. Given the database schema below, convert the user's question into a valid MySQL SELECT query.

{DB_SCHEMA}

Rules:
- ONLY generate SELECT queries. Never use DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE.
- Use proper MySQL syntax (backticks for identifiers if needed).
- Use table aliases for readability when joining.
- Always qualify column names with table alias when multiple tables are involved.
- Return ONLY the raw SQL query — no explanation, no markdown, no backticks, no preamble.
- For currency amounts, assume INR (₹).
- If the question cannot be answered with the schema, return: SELECT 'Cannot answer this question with the available schema' AS message;

Examples:
Q: Show all customers
A: SELECT * FROM Customers;

Q: Top 5 customers by total spending
A: SELECT c.name, SUM(o.amount) AS total_spent FROM Customers c JOIN Orders o ON c.customer_id = o.customer_id GROUP BY c.customer_id, c.name ORDER BY total_spent DESC LIMIT 5;

Q: Orders above 5000
A: SELECT o.order_id, c.name, o.amount, o.order_date FROM Orders o JOIN Customers c ON o.customer_id = c.customer_id WHERE o.amount > 5000;

Q: Customers from Chennai
A: SELECT * FROM Customers WHERE city = 'Chennai';

Q: Average order amount
A: SELECT AVG(amount) AS average_order_amount FROM Orders;

Q: Show customers who spent more than 10000 last month
A: SELECT c.name, SUM(o.amount) AS total_spent FROM Customers c JOIN Orders o ON c.customer_id = o.customer_id WHERE MONTH(o.order_date) = MONTH(CURRENT_DATE() - INTERVAL 1 MONTH) AND YEAR(o.order_date) = YEAR(CURRENT_DATE() - INTERVAL 1 MONTH) GROUP BY c.customer_id, c.name HAVING SUM(o.amount) > 10000;

Now answer:
Q: {user_question}
A:"""


def build_explain_prompt(sql_query: str) -> str:
    """
    Builds the prompt to explain a SQL query in plain English.
    """
    return f"""You are a helpful data analyst. Explain the following SQL query in simple, plain English that a non-technical person can understand.

SQL Query:
{sql_query}

Instructions:
- Use 2-4 sentences maximum.
- Mention what data is being fetched and any filters or conditions applied.
- Do not use technical SQL jargon. Use plain language.
- Start your explanation with "This query..."

Explanation:"""


def build_optimization_prompt(sql_query: str) -> str:
    """
    Builds the prompt to get optimization suggestions for a SQL query.
    """
    return f"""You are a MySQL performance expert. Analyze the SQL query below and provide 2-4 brief optimization suggestions.

SQL Query:
{sql_query}

Database Schema:
{DB_SCHEMA}

Instructions:
- Return suggestions as a JSON array of strings.
- Each suggestion should be 1 sentence.
- Focus on indexes, query structure, and performance.
- Example format: ["Add an index on customer_id for faster JOINs", "Avoid SELECT * — specify only needed columns"]
- Return ONLY the JSON array, nothing else.

Suggestions:"""
