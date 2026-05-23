CREATE DATABASE IF NOT EXISTS expense_tracker;
USE expense_tracker;

-- 1) USER
CREATE TABLE IF NOT EXISTS `user` (
  user_id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(100) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL
);

-- 2) ACCOUNT (where money is stored)
CREATE TABLE IF NOT EXISTS account (
  account_id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  account_name VARCHAR(50) NOT NULL,
  balance DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  CONSTRAINT uk_account_user_name UNIQUE (user_id, account_name),
  CONSTRAINT fk_account_user
    FOREIGN KEY (user_id) REFERENCES `user`(user_id)
    ON DELETE CASCADE
);

-- 3) PAYMENT_TYPE (how payment is made)
CREATE TABLE IF NOT EXISTS payment_type (
  payment_type_id INT PRIMARY KEY AUTO_INCREMENT,
  type_name VARCHAR(50) NOT NULL UNIQUE
);

-- 4) CATEGORY (transaction purpose)
CREATE TABLE IF NOT EXISTS category (
  category_id INT PRIMARY KEY AUTO_INCREMENT,
  category_name VARCHAR(50) NOT NULL UNIQUE
);

-- 5) EXPENSE (core tracker: one row = one transaction)
CREATE TABLE IF NOT EXISTS expense (
  expense_id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  account_id INT NOT NULL,
  category_id INT NOT NULL,
  payment_type_id INT NOT NULL,
  transaction_type ENUM('INCOME', 'EXPENSE') NOT NULL DEFAULT 'EXPENSE',
  amount DECIMAL(10,2) NOT NULL,
  date DATE NOT NULL,
  CONSTRAINT chk_expense_amount CHECK (amount > 0),
  INDEX idx_expense_user_id (user_id),
  INDEX idx_expense_account_id (account_id),
  INDEX idx_expense_category_id (category_id),
  INDEX idx_expense_payment_type_id (payment_type_id),
  INDEX idx_expense_type (transaction_type),
  INDEX idx_expense_date (date),
  CONSTRAINT fk_expense_user
    FOREIGN KEY (user_id) REFERENCES `user`(user_id)
    ON DELETE CASCADE,
  CONSTRAINT fk_expense_account
    FOREIGN KEY (account_id) REFERENCES account(account_id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_expense_category
    FOREIGN KEY (category_id) REFERENCES category(category_id)
    ON DELETE RESTRICT,
  CONSTRAINT fk_expense_payment_type
    FOREIGN KEY (payment_type_id) REFERENCES payment_type(payment_type_id)
    ON DELETE RESTRICT
);

-- 6) REPORT (optional summary table; useful for marks/viva)
CREATE TABLE IF NOT EXISTS report (
  report_id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  total_expense DECIMAL(10,2) NOT NULL,
  month VARCHAR(20) NOT NULL,
  CONSTRAINT uk_report_user_month UNIQUE (user_id, month),
  CONSTRAINT fk_report_user
    FOREIGN KEY (user_id) REFERENCES `user`(user_id)
    ON DELETE CASCADE
);

-- Minimal seed data for demo/testing
INSERT INTO `user` (name, email, password)
SELECT 'Demo User', 'demo@example.com', 'demo123'
WHERE NOT EXISTS (
  SELECT 1 FROM `user` WHERE email = 'demo@example.com'
);

INSERT INTO account (user_id, account_name, balance)
SELECT 1, 'Bank', 50000.00
WHERE NOT EXISTS (
  SELECT 1 FROM account WHERE account_name = 'Bank' AND user_id = 1
);

INSERT INTO account (user_id, account_name, balance)
SELECT 1, 'Cash', 10000.00
WHERE NOT EXISTS (
  SELECT 1 FROM account WHERE account_name = 'Cash' AND user_id = 1
);

INSERT INTO payment_type (type_name)
SELECT 'UPI'
WHERE NOT EXISTS (
  SELECT 1 FROM payment_type WHERE type_name = 'UPI'
);

INSERT INTO payment_type (type_name)
SELECT 'Card'
WHERE NOT EXISTS (
  SELECT 1 FROM payment_type WHERE type_name = 'Card'
);

INSERT INTO payment_type (type_name)
SELECT 'Cash'
WHERE NOT EXISTS (
  SELECT 1 FROM payment_type WHERE type_name = 'Cash'
);

INSERT INTO payment_type (type_name)
SELECT 'Bank Transfer'
WHERE NOT EXISTS (
  SELECT 1 FROM payment_type WHERE type_name = 'Bank Transfer'
);

INSERT INTO category (category_name)
SELECT 'Food'
WHERE NOT EXISTS (
  SELECT 1 FROM category WHERE category_name = 'Food'
);

INSERT INTO category (category_name)
SELECT 'Travel'
WHERE NOT EXISTS (
  SELECT 1 FROM category WHERE category_name = 'Travel'
);

INSERT INTO category (category_name)
SELECT 'Shopping'
WHERE NOT EXISTS (
  SELECT 1 FROM category WHERE category_name = 'Shopping'
);

INSERT INTO category (category_name)
SELECT 'Bills'
WHERE NOT EXISTS (
  SELECT 1 FROM category WHERE category_name = 'Bills'
);

INSERT INTO category (category_name)
SELECT 'Salary'
WHERE NOT EXISTS (
  SELECT 1 FROM category WHERE category_name = 'Salary'
);
