"""
Модуль для роботи з базою даних MySQL
"""
import mysql.connector
from mysql.connector import Error, pooling
from db_config import DB_CONFIG
from datetime import datetime


class Database:
    """Клас для роботи з базою даних"""

    def __init__(self):
        self.connection = None
        self.pool = None
        self.create_database()
        self.create_connection_pool()
        self.connect()
        self.create_tables()

    def create_connection_pool(self):
        """Створення пулу з'єднань"""
        try:
            self.pool = pooling.MySQLConnectionPool(
                pool_name="mypool",
                pool_size=5,
                pool_reset_session=True,
                **DB_CONFIG
            )
            print("Пул з'єднань створено")
        except Error as e:
            print(f"Помилка створення пулу: {e}")
            self.pool = None

    def create_database(self):
        """Створення бази даних, якщо вона не існує"""
        try:
            connection = mysql.connector.connect(
                host=DB_CONFIG['host'],
                user=DB_CONFIG['user'],
                password=DB_CONFIG['password'],
                port=DB_CONFIG['port']
            )
            if connection.is_connected():
                cursor = connection.cursor()
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
                print(f"База даних '{DB_CONFIG['database']}' готова до використання")
                cursor.close()
                connection.close()
        except Error as e:
            print(f"Помилка створення бази даних: {e}")

    def connect(self):
        """Підключення до бази даних"""
        try:
            self.connection = mysql.connector.connect(**DB_CONFIG)
            if self.connection.is_connected():
                print("Успішне підключення до MySQL")
        except Error as e:
            print(f"Помилка підключення до MySQL: {e}")
            self.connection = None

    def create_tables(self):
        """Створення таблиць у базі даних"""
        if not self.connection or not self.connection.is_connected():
            print("Немає підключення до бази даних")
            return

        create_table_query = """
        CREATE TABLE IF NOT EXISTS date_operations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            operation_type VARCHAR(50) NOT NULL,
            date_before_year INT,
            date_before_month INT,
            date_before_day INT,
            date_before VARCHAR(20),
            date_after_year INT NOT NULL,
            date_after_month INT NOT NULL,
            date_after_day INT NOT NULL,
            date_after VARCHAR(20) NOT NULL,
            parameter VARCHAR(50),
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_operation (operation_type),
            INDEX idx_timestamp (timestamp),
            INDEX idx_date_after (date_after)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """

        try:
            cursor = self.connection.cursor()
            cursor.execute(create_table_query)
            self.connection.commit()
            print("Таблиця date_operations створена/перевірена")
            cursor.close()
        except Error as e:
            print(f"Помилка створення таблиці: {e}")

    def save_operation(self, operation_type, date_before, date_after, parameter=None):
        """
        Збереження операції над датою

        :param operation_type: тип операції (increase_year, decrease_month, тощо)
        :param date_before: дата до операції (може бути None для set_date)
        :param date_after: дата після операції
        :param parameter: додатковий параметр (наприклад, кількість днів)
        """
        insert_query = """
        INSERT INTO date_operations
        (operation_type, date_before_year, date_before_month, date_before_day, date_before,
         date_after_year, date_after_month, date_after_day, date_after, parameter)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        conn = None
        try:
            # Отримуємо з'єднання з пулу
            if self.pool:
                conn = self.pool.get_connection()
            else:
                conn = mysql.connector.connect(**DB_CONFIG)

            cursor = conn.cursor()

            # Дані до операції
            if date_before:
                before_year = date_before.year
                before_month = date_before.month
                before_day = date_before.day
                before_formatted = date_before.format()
            else:
                before_year = None
                before_month = None
                before_day = None
                before_formatted = None

            # Дані після операції
            after_year = date_after.year
            after_month = date_after.month
            after_day = date_after.day
            after_formatted = date_after.format()

            values = (
                operation_type,
                before_year, before_month, before_day, before_formatted,
                after_year, after_month, after_day, after_formatted,
                str(parameter) if parameter is not None else None
            )

            cursor.execute(insert_query, values)
            conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Помилка збереження операції: {e}")
            return False
        finally:
            # Повертаємо з'єднання в пул
            if conn and conn.is_connected():
                conn.close()

    def get_all_operations(self, limit=100):
        """Отримання всіх операцій з обмеженням"""
        query = """
        SELECT id, operation_type, date_before, date_after, parameter, timestamp
        FROM date_operations
        ORDER BY timestamp DESC
        LIMIT %s
        """

        conn = None
        try:
            # Отримуємо з'єднання з пулу
            if self.pool:
                conn = self.pool.get_connection()
            else:
                conn = mysql.connector.connect(**DB_CONFIG)

            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, (limit,))
            results = cursor.fetchall()
            cursor.close()

            # Конвертація datetime в рядок для JSON
            for row in results:
                if row['timestamp']:
                    row['timestamp'] = row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')

            return results
        except Error as e:
            print(f"Помилка отримання операцій: {e}")
            return []
        finally:
            if conn and conn.is_connected():
                conn.close()

    def filter_operations(self, operation_type=None, date_from=None, date_to=None, limit=100):
        """
        Вибірка операцій за критеріями

        :param operation_type: тип операції для фільтрації
        :param date_from: дата початку періоду
        :param date_to: дата кінця періоду
        :param limit: максимальна кількість записів
        """
        query = "SELECT id, operation_type, date_before, date_after, parameter, timestamp FROM date_operations WHERE 1=1"
        params = []

        if operation_type and operation_type != 'all':
            query += " AND operation_type = %s"
            params.append(operation_type)

        if date_from:
            query += " AND timestamp >= %s"
            params.append(date_from)

        if date_to:
            query += " AND timestamp <= %s"
            params.append(date_to)

        query += " ORDER BY timestamp DESC LIMIT %s"
        params.append(limit)

        conn = None
        try:
            # Отримуємо з'єднання з пулу
            if self.pool:
                conn = self.pool.get_connection()
            else:
                conn = mysql.connector.connect(**DB_CONFIG)

            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params)
            results = cursor.fetchall()
            cursor.close()

            # Конвертація datetime в рядок для JSON
            for row in results:
                if row['timestamp']:
                    row['timestamp'] = row['timestamp'].strftime('%Y-%m-%d %H:%M:%S')

            return results
        except Error as e:
            print(f"Помилка фільтрації: {e}")
            return []
        finally:
            if conn and conn.is_connected():
                conn.close()

    def get_statistics(self):
        """Отримання статистики операцій"""
        query = """
        SELECT
            operation_type,
            COUNT(*) as count
        FROM date_operations
        GROUP BY operation_type
        ORDER BY count DESC
        """

        conn = None
        try:
            # Отримуємо з'єднання з пулу
            if self.pool:
                conn = self.pool.get_connection()
            else:
                conn = mysql.connector.connect(**DB_CONFIG)

            cursor = conn.cursor(dictionary=True)
            cursor.execute(query)
            results = cursor.fetchall()
            cursor.close()
            return results
        except Error as e:
            print(f"Помилка отримання статистики: {e}")
            return []
        finally:
            if conn and conn.is_connected():
                conn.close()

    def close(self):
        """Закриття з'єднання з базою даних"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("З'єднання з MySQL закрито")
