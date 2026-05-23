# Expense Tracker (Flask + MySQL)

## Tech Stack
- Frontend: HTML, CSS
- Backend: Python (Flask)
- Database: MySQL

## Project Structure
expense_tracker/
|-- app.py
|-- schema.sql
|-- requirements.txt
|-- .env.example
|-- templates/
|   |-- index.html
|   |-- dashboard.html
|   |-- add_expense.html
|   `-- report.html
`-- static/
    `-- style.css

## Setup
1. Install dependencies:
   pip install -r requirements.txt

2. Create database and tables:
   mysql -u root -p < schema.sql

3. Configure DB credentials:
   - Copy `.env.example` to `.env`
   - Set correct values for `DB_USER` and `DB_PASSWORD`
   - Example `.env`:
     DB_HOST=localhost
     DB_USER=root
     DB_PASSWORD=your_mysql_password
     DB_NAME=expense_tracker

4. Run app:
   python app.py

5. Open:
   http://127.0.0.1:5000/login

## Common Error
If you see MySQL error `1045 (Access denied)`:
- Your MySQL username/password is wrong for current `.env`
- Update `DB_USER`/`DB_PASSWORD` in `.env`
- Restart the Flask app

## Flow
User -> HTML Form -> Flask (Python) -> MySQL -> Response

## Viva Explanation
- User enters expense details in `add_expense.html`.
- Flask receives POST data at `/add`.
- Flask executes INSERT query into `expense` table.
- MySQL stores the record with current date.
- Dashboard and report routes fetch aggregate + recent data and render updated output.
