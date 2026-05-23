import os
from datetime import datetime, timedelta
from functools import wraps
from contextlib import contextmanager

from flask import Flask, flash, redirect, render_template, request, session, url_for
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

# Disable static file caching for development
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
@app.after_request
def add_header(response):
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    return response

# Load .env file manually into environment variables
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env')
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, val = line.split('=', 1)
                os.environ[key.strip()] = val.strip().strip("'").strip('"')

app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "expense_tracker"),
}

DB_DEBUG_SQL = os.getenv("DB_DEBUG_SQL", "1") == "1"

def print_sql_output(title, cursor=None, rows=None):
    if not DB_DEBUG_SQL:
        return

    print(f"\n========== DBMS DEBUG: {title} ==========")
    if cursor is not None and getattr(cursor, "statement", None):
        print("Executed Query:")
        print(cursor.statement)
    if rows is not None:
        print("Output:")
        if not rows:
            print("No rows returned.")
        else:
            if isinstance(rows, dict):
                rows = [rows]
            for row in rows:
                print(row)
    print("========================================\n")

@contextmanager
def db_cursor(dictionary=True):
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=dictionary)
        yield cursor, conn
    finally:
        if conn and conn.is_connected():
            conn.close()

def ensure_schema():
    # Connect without database first to ensure it exists
    conn_params = DB_CONFIG.copy()
    db_name = conn_params.pop('database')
    try:
        temp_conn = mysql.connector.connect(**conn_params)
        temp_cursor = temp_conn.cursor()
        temp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")
        temp_cursor.close()
        temp_conn.close()
    except Error as e:
        print(f"Database Pre-check Error: {e}")

    with db_cursor(dictionary=True) as (cursor, conn):
        # Use a buffered cursor for the schema check queries
        cursor = conn.cursor(buffered=True, dictionary=True)

        cursor.execute("CREATE TABLE IF NOT EXISTS user (user_id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100), email VARCHAR(100) UNIQUE, password VARCHAR(255))")
        cursor.execute("CREATE TABLE IF NOT EXISTS category (category_id INT AUTO_INCREMENT PRIMARY KEY, category_name VARCHAR(100) UNIQUE)")
        cursor.execute("CREATE TABLE IF NOT EXISTS payment_type (payment_type_id INT AUTO_INCREMENT PRIMARY KEY, type_name VARCHAR(100) UNIQUE)")
        cursor.execute("CREATE TABLE IF NOT EXISTS account (account_id INT AUTO_INCREMENT PRIMARY KEY, user_id INT, account_name VARCHAR(100), balance DECIMAL(15,2) DEFAULT 0, UNIQUE KEY uk_account_user_name (user_id, account_name), FOREIGN KEY(user_id) REFERENCES user(user_id))")
        cursor.execute("CREATE TABLE IF NOT EXISTS expense (expense_id INT AUTO_INCREMENT PRIMARY KEY, user_id INT, account_id INT, category_id INT, payment_type_id INT, amount DECIMAL(15,2), date DATE, transaction_type ENUM('INCOME', 'EXPENSE') DEFAULT 'EXPENSE')")
        
        # Ensure password column is long enough (prevents hash truncation)
        try:
            cursor.execute("ALTER TABLE user MODIFY COLUMN password VARCHAR(255) NOT NULL")
            conn.commit()
        except Error: pass

        # Robust cleanup: Ensure UNIQUE email constraint exists and remove duplicates
        try:
            # 1. Check if unique index exists
            cursor.execute("SHOW INDEX FROM user WHERE Column_name = 'email'")
            if not cursor.fetchone():
                # 2. Remove duplicates keeping the highest ID (most recent) before adding constraint
                cursor.execute("""
                    DELETE t1 FROM user t1
                    INNER JOIN user t2 
                    WHERE t1.user_id < t2.user_id AND t1.email = t2.email
                """)
                # 3. Add the unique constraint
                cursor.execute("ALTER TABLE user ADD UNIQUE (email)")
            conn.commit()
        except Error:
            conn.rollback()

        # Ensure transaction_type column exists if table was created by an older version
        try:
            cursor.execute("SHOW COLUMNS FROM expense LIKE 'transaction_type'")
            if not cursor.fetchone():
                cursor.execute("ALTER TABLE expense ADD COLUMN transaction_type ENUM('INCOME', 'EXPENSE') NOT NULL DEFAULT 'EXPENSE' AFTER payment_type_id")
        except Error: pass

        # Seed basic data
        for cat in ['Food', 'Salary', 'Rent', 'Shopping', 'Travel', 'Utilities', 'Health', 'Entertainment']:
            cursor.execute("INSERT IGNORE INTO category (category_name) VALUES (%s)", (cat,))
        for pt in ['Cash', 'Bank Transfer', 'UPI', 'Card']:
            cursor.execute("INSERT IGNORE INTO payment_type (type_name) VALUES (%s)", (pt,))
        
        # Seed Demo User (hashed password: demo123)
        hashed_pw = generate_password_hash('demo123')
        print("System: Syncing Demo User credentials...")
        cursor.execute("""
            INSERT INTO user (name, email, password) 
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE 
            password = VALUES(password), name = VALUES(name)
        """, ('Demo User', 'demo@example.com', hashed_pw))
        conn.commit()
        cursor.execute("SELECT user_id FROM user WHERE email = %s", ('demo@example.com',))
        demo_user = cursor.fetchone()
        if demo_user:
            for account_name in ("Main Wallet", "Savings"):
                cursor.execute(
                    "SELECT account_id FROM account WHERE user_id = %s AND account_name = %s LIMIT 1",
                    (demo_user["user_id"], account_name),
                )
                if not cursor.fetchone():
                    cursor.execute(
                        "INSERT INTO account (user_id, account_name, balance) VALUES (%s, %s, %s)",
                        (demo_user["user_id"], account_name, 0),
                    )
            conn.commit()
        print("System: Demo User is ready (demo@example.com / demo123)")

        cursor.execute("SHOW TABLES")
        print_sql_output("DATABASE TABLES CREATED / AVAILABLE", cursor, cursor.fetchall())

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorated_function

@app.route("/")
@login_required
def index():
    home_stats = {
        "income": 0,
        "expense": 0,
        "balance": 0,
        "transactions": 0,
    }
    recent = []
    try:
        with db_cursor() as (cursor, conn):
            cursor.execute("""
                SELECT
                    COALESCE(SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE 0 END), 0) as income,
                    COALESCE(SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END), 0) as expense,
                    COUNT(*) as transactions
                FROM expense
                WHERE user_id = %s
            """, (session["user_id"],))
            totals = cursor.fetchone()
            income = float(totals["income"])
            expense = float(totals["expense"])
            home_stats = {
                "income": income,
                "expense": expense,
                "balance": income - expense,
                "transactions": int(totals["transactions"]),
            }

            cursor.execute("""
                SELECT e.*, c.category_name
                FROM expense e
                JOIN category c ON e.category_id = c.category_id
                WHERE e.user_id = %s
                ORDER BY e.date DESC, e.expense_id DESC
                LIMIT 4
            """, (session["user_id"],))
            recent = cursor.fetchall()
    except Error as e:
        flash(f"Database Error: {e}", "error")

    return render_template(
        "index.html",
        user_name=session.get("user_name", "User"),
        home_stats=home_stats,
        recent=recent,
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    next_url = request.args.get('next') or request.form.get('next_url') or url_for('index')
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        
        try:
            with db_cursor() as (cursor, conn):
                # Querying with ORDER BY ensures we pick the most recent record if duplicates somehow exist
                cursor.execute("SELECT * FROM user WHERE email = %s ORDER BY user_id DESC LIMIT 1", (email,))
                user = cursor.fetchone()
                
                if user and check_password_hash(user["password"], password):
                    session["user_id"] = user["user_id"]
                    session["user_name"] = user["name"]
                    return redirect(next_url)
                else:
                    flash("Invalid credentials", "error")
        except Error as e:
            flash(f"Database connection error: {e}", "error")

    return render_template("login.html", next_url=next_url)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/add", methods=["GET", "POST"])
@login_required
def add_expense():
    try:
        with db_cursor() as (cursor, conn):
            if request.method == "POST":
                amount = request.form.get("amount")
                date = request.form.get("transaction_date")
                cat_id = request.form.get("category")
                acc_id = request.form.get("account")
                pay_id = request.form.get("payment")
                t_type = request.form.get("transaction_type")

                if not amount or not date or not cat_id or not acc_id or not pay_id:
                    flash("Please fill all required fields", "error")
                else:
                    cursor.execute("""
                        INSERT INTO expense (user_id, account_id, category_id, payment_type_id, amount, date, transaction_type)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """, (session["user_id"], acc_id, cat_id, pay_id, amount, date, t_type))
                    print_sql_output("INSERT EXPENSE", cursor)
                    new_expense_id = cursor.lastrowid
                    conn.commit()
                    cursor.execute("""
                        SELECT e.expense_id, u.name, a.account_name, c.category_name,
                               p.type_name, e.transaction_type, e.amount, e.date
                        FROM expense e
                        JOIN user u ON e.user_id = u.user_id
                        JOIN account a ON e.account_id = a.account_id
                        JOIN category c ON e.category_id = c.category_id
                        JOIN payment_type p ON e.payment_type_id = p.payment_type_id
                        WHERE e.expense_id = %s
                    """, (new_expense_id,))
                    print_sql_output("INSERTED ROW CHECK", cursor, cursor.fetchone())
                    return redirect(url_for("dashboard"))

            cursor.execute("SELECT * FROM category")
            categories = cursor.fetchall()
            cursor.execute("SELECT * FROM account WHERE user_id = %s", (session["user_id"],))
            accounts = cursor.fetchall()
            if not accounts:
                try:
                    cursor.execute("INSERT INTO account (user_id, account_name, balance) VALUES (%s, 'Main Wallet', 0)", (session["user_id"],))
                    conn.commit()
                    cursor.execute("SELECT * FROM account WHERE user_id = %s", (session["user_id"],))
                    accounts = cursor.fetchall()
                except Error: pass
                
            cursor.execute("SELECT * FROM payment_type")
            payments = cursor.fetchall()
            
            return render_template("add_expense.html", 
                                   categories=categories, 
                                   accounts=accounts, 
                                   payments=payments, 
                                   today_date=datetime.today().strftime('%Y-%m-%d'))
    except Error as e:
        flash(f"Database Error: {e}", "error")
        return redirect(url_for('index'))

@app.route("/dashboard")
@login_required
def dashboard():
    selected_month = request.args.get('month')
    try:
        with db_cursor() as (cursor, conn):
            # Fetch available months from database to populate the filter dropdown
            cursor.execute("SELECT DISTINCT DATE_FORMAT(date, '%Y-%m') as month FROM expense WHERE user_id = %s ORDER BY month DESC", (session["user_id"],))
            available_months = [row['month'] for row in cursor.fetchall()]

            # If no month selected, default to the most recent month with data, or current month if no data
            if not selected_month:
                if available_months:
                    selected_month = available_months[0]
                else:
                    selected_month = datetime.today().strftime('%Y-%m')
            
            if selected_month and selected_month not in available_months:
                available_months.insert(0, selected_month)
                available_months.sort(reverse=True)

            # Calculate previous month for comparison
            current_date_obj = datetime.strptime(selected_month, '%Y-%m')
            prev_month_str = (current_date_obj.replace(day=1) - timedelta(days=1)).strftime('%Y-%m')
            
            cursor.execute("""
                SELECT 
                    COALESCE(SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE 0 END), 0) as income,
                    COALESCE(SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END), 0) as expense
                FROM expense 
                WHERE user_id = %s AND DATE_FORMAT(date, '%Y-%m') = %s
            """, (session["user_id"], prev_month_str))
            prev_totals = cursor.fetchone()

            cursor.execute("""
                SELECT 
                    COALESCE(SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE 0 END), 0) as income,
                    COALESCE(SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END), 0) as expense
                FROM expense 
                WHERE user_id = %s AND DATE_FORMAT(date, '%Y-%m') = %s
            """, (session["user_id"], selected_month))
            totals = cursor.fetchone()
            
            cursor.execute("""
                SELECT e.*, c.category_name, a.account_name, p.type_name
                FROM expense e
                JOIN category c ON e.category_id = c.category_id
                JOIN account a ON e.account_id = a.account_id
                JOIN payment_type p ON e.payment_type_id = p.payment_type_id
                WHERE e.user_id = %s AND DATE_FORMAT(e.date, '%Y-%m') = %s
                ORDER BY date DESC
            """, (session["user_id"], selected_month))
            data = cursor.fetchall()

            # Data for Doughnut Chart (Expenses by Category)
            cursor.execute("""
                SELECT c.category_name, SUM(e.amount) as total_amount
                FROM expense e
                JOIN category c ON e.category_id = c.category_id
                WHERE e.user_id = %s AND e.transaction_type = 'EXPENSE' AND DATE_FORMAT(e.date, '%Y-%m') = %s
                GROUP BY c.category_name
                ORDER BY total_amount DESC
            """, (session["user_id"], selected_month))
            chart_data = cursor.fetchall()
            chart_labels = [row['category_name'] for row in chart_data]
            chart_values = [float(row['total_amount']) for row in chart_data]
            
            i = float(totals['income'])
            e = float(totals['expense'])
            pi = float(prev_totals['income'])
            pe = float(prev_totals['expense'])

            # Generate Spending Analysis Report
            analysis = []
            if pi > 0:
                inc_change = ((i - pi) / pi) * 100
                status = "increased" if inc_change >= 0 else "decreased"
                analysis.append(f"Your income has {status} by {abs(inc_change):.1f}% compared to last month.")
            
            if pe > 0:
                exp_change = ((e - pe) / pe) * 100
                if exp_change > 0:
                    analysis.append(f"Spending is up by {exp_change:.1f}% this month.")
                else:
                    analysis.append(f"Great work! Your spending dropped by {abs(exp_change):.1f}%.")
            
            if chart_data:
                analysis.append(f"The bulk of your spending went to {chart_data[0]['category_name']} (₹{float(chart_data[0]['total_amount']):,.2f}).")
            
            summary_report = " ".join(analysis) if analysis else "Start tracking your finances to see your monthly analysis here."

            return render_template("dashboard.html", 
                                   total_income=i, 
                                   total_expense=e, 
                                   net_balance=i-e, 
                                   prev_income=pi,
                                   prev_expense=pe,
                                   summary_report=summary_report,
                                   data=data,
                                   chart_labels=chart_labels,
                                   chart_values=chart_values,
                                   available_months=available_months,
                                   selected_month=selected_month)
    except Error as e:
        flash(f"Database Error: {e}", "error")
        return redirect(url_for('login'))

@app.route("/report")
@login_required
def report():
    selected_month = request.args.get('month')
    try:
        with db_cursor() as (cursor, conn):
            # Fetch available months
            cursor.execute("SELECT DISTINCT DATE_FORMAT(date, '%Y-%m') as month FROM expense WHERE user_id = %s ORDER BY month DESC", (session["user_id"],))
            available_months = [row['month'] for row in cursor.fetchall()]
            
            # If no month selected, default to the most recent month with data
            if not selected_month:
                if available_months:
                    selected_month = available_months[0]
                else:
                    selected_month = datetime.today().strftime('%Y-%m')

            if selected_month and selected_month not in available_months:
                available_months.insert(0, selected_month)
                available_months.sort(reverse=True)

            cursor.execute("""
                SELECT c.category_name, SUM(e.amount) as total_amount
                FROM expense e
                JOIN category c ON e.category_id = c.category_id
                WHERE e.user_id = %s AND e.transaction_type = 'EXPENSE' AND DATE_FORMAT(e.date, '%Y-%m') = %s
                GROUP BY c.category_name
            """, (session["user_id"], selected_month))
            report_data = cursor.fetchall()
            
            # Fetch Monthly Spending Data (last 6 months)
            cursor.execute("""
                SELECT DATE_FORMAT(date, '%Y-%m') as month, SUM(amount) as total
                FROM expense
                WHERE user_id = %s AND transaction_type = 'EXPENSE'
                GROUP BY month
                ORDER BY month DESC LIMIT 6
            """, (session["user_id"],))
            monthly_data = cursor.fetchall()
            # Reverse to show chronological order
            monthly_data.reverse()
            monthly_labels = [row['month'] for row in monthly_data]
            monthly_values = [float(row['total']) for row in monthly_data]

            cursor.execute("""
                SELECT 
                    COALESCE(SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE 0 END), 0) as income,
                    COALESCE(SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END), 0) as expense
                FROM expense 
                WHERE user_id = %s AND DATE_FORMAT(date, '%Y-%m') = %s
            """, (session["user_id"], selected_month))
            totals = cursor.fetchone()
            
            i = float(totals['income'])
            e = float(totals['expense'])
            return render_template("report.html", 
                                 total_income=i, 
                                 total_expense=e, 
                                 net_balance=i-e, 
                                 report_data=report_data,
                                 monthly_labels=monthly_labels,
                                 monthly_values=monthly_values,
                                 available_months=available_months,
                                 selected_month=selected_month)
    except Error as e:
        flash(f"Database Error: {e}", "error")
        return redirect(url_for('dashboard'))

@app.route("/delete/<int:expense_id>", methods=["POST"])
@login_required
def delete_transaction(expense_id):
    with db_cursor() as (cursor, conn):
        cursor.execute("DELETE FROM expense WHERE expense_id = %s AND user_id = %s", (expense_id, session["user_id"]))
        print_sql_output("DELETE TRANSACTION", cursor)
        conn.commit()
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    try:
        ensure_schema()
    except Exception as e:
        print(f"DB Init Error: {e}")
    app.run(debug=True)
