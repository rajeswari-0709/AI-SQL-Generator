# AI SQL Generator

An AI-powered web application that converts natural language questions into SQL queries using Large Language Models (LLMs). Built with Django, MySQL, and OpenAI/OpenRouter, it enables users to generate, explain, optimize, and execute SQL queries through an intuitive web interface.

---

## Features

- Convert natural language into SQL queries
- Execute SQL queries on a MySQL database
- Explain SQL queries in simple English
- Suggest SQL query optimizations
- View database schema
- Query history with execution statistics
- Export query results as CSV
- Interactive dashboard with analytics
- Responsive modern UI with dark mode
- Voice input support

---

## Tech Stack

- **Backend:** Django (Python)
- **Database:** MySQL
- **AI:** OpenAI / OpenRouter API
- **Frontend:** HTML, CSS, JavaScript
- **ORM:** Django ORM

---

## Project Structure

```
AI-SQL-Generator/
│
├── generator/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── validator.py
│   ├── executor.py
│   ├── prompts.py
│   └── urls.py
│
├── sqlassistant/
├── setup_database.sql
├── requirements.txt
├── .env
└── manage.py
```

---

## Database Schema

The project uses a sample company database containing:

- Customers
- Products
- Orders
- Employees

The SQL script automatically creates the database and inserts sample records.

---

## Installation

### 1. Clone Repository

```bash
git clone https://github.com/yourusername/AI-SQL-Generator.git
cd AI-SQL-Generator
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Create MySQL Database

Open MySQL Workbench and execute:

```sql
setup_database.sql
```

### 4. Configure Environment Variables

Create a `.env` file.

Example:

```env
OPENROUTER_API_KEY=your_api_key
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=CompanyDB
DJANGO_SECRET_KEY=your_secret_key
```

### 5. Run Migrations

```bash
cd sqlassistant
python manage.py makemigrations
python manage.py migrate
```

### 6. Start Server

```bash
python manage.py runserver
```

Open:

```
http://127.0.0.1:8000
```

---

## Example Questions

- Show all customers from Chennai.
- List the top 10 highest-value orders.
- Find products priced above ₹10,000.
- Show monthly sales.
- Which customer placed the most orders?
- Display employees earning more than ₹50,000.

---

## Screenshots

Add screenshots of:

- Home Page
- SQL Generation
- Query Results
- Dashboard
- Query History

---

## Security

The application validates generated SQL before execution and blocks potentially dangerous commands such as:

- DROP
- DELETE
- UPDATE
- ALTER
- TRUNCATE

Only safe read-only queries are allowed.

---

## Future Improvements

- User authentication
- Multi-database support
- Query visualization with charts
- SQL formatting
- Download reports as PDF
- Conversation history
- Support for PostgreSQL and SQL Server

---

## Author

**Rajeswari B**

GitHub: https://github.com/rajeswari-0709

---

## License

This project is intended for educational and learning purposes.
