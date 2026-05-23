import os

import mysql.connector
from mysql.connector import Error


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ENV_PATH = os.path.join(BASE_DIR, ".env")

if os.path.exists(ENV_PATH):
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip().strip("'").strip('"')

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": os.getenv("DB_NAME", "expense_tracker"),
}


def print_rows(title, query, rows):
    print(f"\n========== {title} ==========")
    print("SQL Query:")
    print(query.strip())
    print("\nOutput:")

    if not rows:
        print("No data found.")
        return

    for row in rows:
        print(row)


def run_query(cursor, title, query, params=None):
    cursor.execute(query, params or ())
    print_rows(title, cursor.statement, cursor.fetchall())


def main():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True)

        run_query(cursor, "DATABASE TABLES", "SHOW TABLES")

        run_query(cursor, "USER TABLE STRUCTURE", "DESCRIBE user")
        run_query(cursor, "EXPENSE TABLE STRUCTURE", "DESCRIBE expense")

        run_query(
            cursor,
            "TOTAL RECORDS IN EACH TABLE",
            """
            SELECT 'user' AS table_name, COUNT(*) AS total_records FROM user
            UNION ALL
            SELECT 'account', COUNT(*) FROM account
            UNION ALL
            SELECT 'category', COUNT(*) FROM category
            UNION ALL
            SELECT 'payment_type', COUNT(*) FROM payment_type
            UNION ALL
            SELECT 'expense', COUNT(*) FROM expense
            """,
        )

        run_query(
            cursor,
            "ALL USERS",
            "SELECT user_id, name, email FROM user",
        )

        run_query(
            cursor,
            "CATEGORY MASTER DATA",
            "SELECT * FROM category",
        )

        run_query(
            cursor,
            "PAYMENT TYPE MASTER DATA",
            "SELECT * FROM payment_type",
        )

        run_query(
            cursor,
            "EXPENSE TRANSACTIONS WITH JOIN OUTPUT",
            """
            SELECT
                e.expense_id,
                u.name AS user_name,
                a.account_name,
                c.category_name,
                p.type_name AS payment_type,
                e.transaction_type,
                e.amount,
                e.date
            FROM expense e
            JOIN user u ON e.user_id = u.user_id
            JOIN account a ON e.account_id = a.account_id
            JOIN category c ON e.category_id = c.category_id
            JOIN payment_type p ON e.payment_type_id = p.payment_type_id
            ORDER BY e.expense_id DESC
            LIMIT 10
            """,
        )

        run_query(
            cursor,
            "MONTHLY INCOME AND EXPENSE SUMMARY",
            """
            SELECT
                DATE_FORMAT(date, '%Y-%m') AS month,
                SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE 0 END) AS total_income,
                SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END) AS total_expense,
                SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE -amount END) AS net_balance
            FROM expense
            GROUP BY DATE_FORMAT(date, '%Y-%m')
            ORDER BY month DESC
            """,
        )

        cursor.close()
        conn.close()

    except Error as e:
        print(f"Database Error: {e}")


if __name__ == "__main__":
    main()
