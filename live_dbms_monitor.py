import os
import time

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


LATEST_TRANSACTIONS_QUERY = """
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
"""

SUMMARY_QUERY = """
SELECT
    COUNT(*) AS total_transactions,
    COALESCE(SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE 0 END), 0) AS total_income,
    COALESCE(SUM(CASE WHEN transaction_type = 'EXPENSE' THEN amount ELSE 0 END), 0) AS total_expense,
    COALESCE(SUM(CASE WHEN transaction_type = 'INCOME' THEN amount ELSE -amount END), 0) AS net_balance
FROM expense
"""


def clear_terminal():
    os.system("cls" if os.name == "nt" else "clear")


def print_table(rows):
    if not rows:
        print("No transactions found. Add one from the web app.")
        return

    headers = [
        "ID",
        "User",
        "Account",
        "Category",
        "Payment",
        "Type",
        "Amount",
        "Date",
    ]
    widths = [5, 14, 14, 14, 16, 9, 12, 12]
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-" * 108)

    for row in rows:
        values = [
            row["expense_id"],
            row["user_name"],
            row["account_name"],
            row["category_name"],
            row["payment_type"],
            row["transaction_type"],
            row["amount"],
            row["date"],
        ]
        print(" | ".join(str(value).ljust(widths[index])[:widths[index]] for index, value in enumerate(values)))


def main():
    print("Starting live DBMS monitor. Press Ctrl+C to stop.")
    time.sleep(1)

    while True:
        try:
            conn = mysql.connector.connect(**DB_CONFIG)
            cursor = conn.cursor(dictionary=True)

            cursor.execute(SUMMARY_QUERY)
            summary = cursor.fetchone()

            cursor.execute(LATEST_TRANSACTIONS_QUERY)
            transactions = cursor.fetchall()

            clear_terminal()
            print("LIVE DBMS OUTPUT - Expense Tracker")
            print("This screen refreshes every 2 seconds.")
            print("Add, update, or delete data in the web app and watch this output change.\n")

            print("SQL Query 1: Summary")
            print(SUMMARY_QUERY.strip())
            print("\nSummary Output:")
            print(summary)

            print("\nSQL Query 2: Latest Transactions With JOIN")
            print(LATEST_TRANSACTIONS_QUERY.strip())
            print("\nLatest Transaction Output:")
            print_table(transactions)

            cursor.close()
            conn.close()
            time.sleep(2)

        except KeyboardInterrupt:
            print("\nLive monitor stopped.")
            break
        except Error as e:
            clear_terminal()
            print(f"Database Error: {e}")
            print("Retrying in 2 seconds...")
            time.sleep(2)


if __name__ == "__main__":
    main()
