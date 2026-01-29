"""
Модуль для работы с базой данных системы управления заказами
"""
import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Tuple, Optional
import json

class OrderManagementDB:
    """Класс для управления базой данных заказов и складских запасов"""
    
    def __init__(self, db_path: str = "order_system.db"):
        """
        Инициализация подключения к БД
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        self.init_database()
    
    def connect(self):
        """Подключение к базе данных"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.cursor = self.connection.cursor()
            print(f"✓ Подключение к БД: {self.db_path}")
        except sqlite3.Error as e:
            print(f"✗ Ошибка подключения к БД: {e}")
    
    def disconnect(self):
        """Отключение от базы данных"""
        if self.connection:
            self.connection.close()
            print("✓ Отключение от БД")
    
    def init_database(self):
        """Инициализация структуры базы данных"""
        self.connect()
        
        # Таблица товаров
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL UNIQUE,
                description TEXT,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                sku TEXT UNIQUE,
                category TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица клиентов
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_name TEXT NOT NULL,
                email TEXT UNIQUE,
                phone TEXT,
                address TEXT,
                city TEXT,
                postal_code TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Таблица заказов
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'Обработка',
                total_amount REAL NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
            )
        ''')
        
        # Таблица позиций заказов
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS order_items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES orders (order_id),
                FOREIGN KEY (product_id) REFERENCES products (product_id)
            )
        ''')
        
        # Таблица для отслеживания движения товаров
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory_log (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                quantity_change INTEGER NOT NULL,
                reason TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (product_id) REFERENCES products (product_id)
            )
        ''')
        
        self.connection.commit()
        print("✓ База да��ных инициализирована")
    
    # ============= ОПЕРАЦИИ С ТОВАРАМИ =============
    
    def add_product(self, name: str, price: float, quantity: int = 0, 
                   sku: str = None, category: str = None, description: str = None) -> bool:
        try:
            self.cursor.execute('''
                INSERT INTO products (product_name, price, quantity, sku, category, description)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, price, quantity, sku, category, description))
            
            self.connection.commit()
            product_id = self.cursor.lastrowid
            
            # Логирование добавления товара
            self.cursor.execute('''
                INSERT INTO inventory_log (product_id, action, quantity_change, reason)
                VALUES (?, ?, ?, ?)
            ''', (product_id, 'ДОБАВЛЕНИЕ', quantity, 'Начальный запас'))
            
            self.connection.commit()
            print(f"✓ Товар '{name}' добавлен (ID: {product_id})")
            return True
            
        except sqlite3.IntegrityError as e:
            print(f"✗ Ошибка: Товар с названием '{name}' уже существует")
            return False
        except Exception as e:
            print(f"✗ Ошибка при добавлении товара: {e}")
            return False
    
    def get_product(self, product_id: int) -> Optional[Dict]:
        try:
            self.cursor.execute('SELECT * FROM products WHERE product_id = ?', (product_id,))
            row = self.cursor.fetchone()
            
            if row:
                return {
                    'product_id': row[0],
                    'product_name': row[1],
                    'description': row[2],
                    'price': row[3],
                    'quantity': row[4],
                    'sku': row[5],
                    'category': row[6],
                    'created_at': row[7],
                    'updated_at': row[8]
                }
            return None
        except Exception as e:
            print(f"✗ Ошибка при получении товара: {e}")
            return None
    
    def get_all_products(self) -> List[Dict]:
        try:
            self.cursor.execute('SELECT * FROM products ORDER BY product_id')
            rows = self.cursor.fetchall()
            
            products = []
            for row in rows:
                products.append({
                    'product_id': row[0],
                    'product_name': row[1],
                    'description': row[2],
                    'price': row[3],
                    'quantity': row[4],
                    'sku': row[5],
                    'category': row[6],
                    'created_at': row[7],
                    'updated_at': row[8]
                })
            return products
        except Exception as e:
            print(f"✗ Ошибка при получении товаров: {e}")
            return []
    
    def update_product(self, product_id: int, **kwargs) -> bool:
        try:
            allowed_fields = {
                'name': 'product_name',
                'price': 'price',
                'quantity': 'quantity',
                'sku': 'sku',
                'category': 'category',
                'description': 'description'
            }
            
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    updates.append(f"{allowed_fields[key]} = ?")
                    values.append(value)
            
            if not updates:
                print("✗ Нет полей для обновления")
                return False
            
            updates.append("updated_at = CURRENT_TIMESTAMP")
            values.append(product_id)
            
            query = f"UPDATE products SET {', '.join(updates)} WHERE product_id = ?"
            self.cursor.execute(query, values)
            self.connection.commit()
            
            print(f"✓ Товар ID {product_id} обновлен")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при обновлении товара: {e}")
            return False
    
    def delete_product(self, product_id: int) -> bool:
        try:
            product = self.get_product(product_id)
            if not product:
                print(f"✗ Товар с ID {product_id} не найден")
                return False
            
            self.cursor.execute('DELETE FROM order_items WHERE product_id = ?', (product_id,))
            self.cursor.execute('DELETE FROM inventory_log WHERE product_id = ?', (product_id,))
            self.cursor.execute('DELETE FROM products WHERE product_id = ?', (product_id,))
            
            self.connection.commit()
            print(f"✓ Товар '{product['product_name']}' удален")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при удалении товара: {e}")
            return False
    
    # ============= ОПЕРАЦИИ С КЛИЕНТАМИ =============
    
    def add_customer(self, name: str, email: str = None, phone: str = None,
                    address: str = None, city: str = None, postal_code: str = None) -> bool:
        try:
            self.cursor.execute('''
                INSERT INTO customers (customer_name, email, phone, address, city, postal_code)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (name, email, phone, address, city, postal_code))
            
            self.connection.commit()
            customer_id = self.cursor.lastrowid
            print(f"✓ Клиент '{name}' добавлен (ID: {customer_id})")
            return True
            
        except sqlite3.IntegrityError:
            print(f"✗ Ошибка: Клиент с email '{email}' уже существует")
            return False
        except Exception as e:
            print(f"✗ Ошибка при добавлении клиента: {e}")
            return False
    
    def get_customer(self, customer_id: int) -> Optional[Dict]:
        try:
            self.cursor.execute('SELECT * FROM customers WHERE customer_id = ?', (customer_id,))
            row = self.cursor.fetchone()
            
            if row:
                return {
                    'customer_id': row[0],
                    'customer_name': row[1],
                    'email': row[2],
                    'phone': row[3],
                    'address': row[4],
                    'city': row[5],
                    'postal_code': row[6],
                    'created_at': row[7],
                    'updated_at': row[8]
                }
            return None
        except Exception as e:
            print(f"✗ Ошибка при получении клиента: {e}")
            return None
    
    def get_all_customers(self) -> List[Dict]:
        try:
            self.cursor.execute('SELECT * FROM customers ORDER BY customer_id')
            rows = self.cursor.fetchall()
            
            customers = []
            for row in rows:
                customers.append({
                    'customer_id': row[0],
                    'customer_name': row[1],
                    'email': row[2],
                    'phone': row[3],
                    'address': row[4],
                    'city': row[5],
                    'postal_code': row[6],
                    'created_at': row[7],
                    'updated_at': row[8]
                })
            return customers
        except Exception as e:
            print(f"✗ Ошибка при получении клиентов: {e}")
            return []
    
    def update_customer(self, customer_id: int, **kwargs) -> bool:
        try:
            allowed_fields = {
                'name': 'customer_name',
                'email': 'email',
                'phone': 'phone',
                'address': 'address',
                'city': 'city',
                'postal_code': 'postal_code'
            }
            
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    updates.append(f"{allowed_fields[key]} = ?")
                    values.append(value)
            
            if not updates:
                print("✗ Нет полей для обновления")
                return False
            
            updates.append("updated_at = CURRENT_TIMESTAMP")
            values.append(customer_id)
            
            query = f"UPDATE customers SET {', '.join(updates)} WHERE customer_id = ?"
            self.cursor.execute(query, values)
            self.connection.commit()
            
            print(f"✓ Клиент ID {customer_id} обновлен")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при обновлении клиента: {e}")
            return False
    
    def delete_customer(self, customer_id: int) -> bool:
        try:
            customer = self.get_customer(customer_id)
            if not customer:
                print(f"✗ Клиент с ID {customer_id} не найден")
                return False
            
            # Удаляем связанные заказы
            self.cursor.execute('SELECT order_id FROM orders WHERE customer_id = ?', (customer_id,))
            orders = self.cursor.fetchall()
            
            for order in orders:
                self.cursor.execute('DELETE FROM order_items WHERE order_id = ?', (order[0],))
            
            self.cursor.execute('DELETE FROM orders WHERE customer_id = ?', (customer_id,))
            self.cursor.execute('DELETE FROM customers WHERE customer_id = ?', (customer_id,))
            
            self.connection.commit()
            print(f"✓ Клиент '{customer['customer_name']}' удален")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при удалении клиента: {e}")
            return False
    
    # ============= ОПЕРАЦИИ С ЗАКАЗАМИ =============
    
    def create_order(self, customer_id: int, items: List[Dict]) -> Optional[int]:
        try:
            if not self.get_customer(customer_id):
                print(f"✗ Клиент с ID {customer_id} не найден")
                return None
            
            # Проверка наличия товара
            total_amount = 0
            for item in items:
                product = self.get_product(item['product_id'])
                if not product:
                    print(f"✗ Товар ID {item['product_id']} не найден")
                    return None
                
                if product['quantity'] < item['quantity']:
                    print(f"✗ Недостаточно товара '{product['product_name']}' на складе")
                    return None
                
                total_amount += product['price'] * item['quantity']
            
            # Создание заказа
            self.cursor.execute('''
                INSERT INTO orders (customer_id, total_amount, status)
                VALUES (?, ?, ?)
            ''', (customer_id, total_amount, 'Обработка'))
            
            self.connection.commit()
            order_id = self.cursor.lastrowid
            
            # Добавление товаров в заказ
            for item in items:
                product = self.get_product(item['product_id'])
                unit_price = product['price']
                subtotal = unit_price * item['quantity']
                
                self.cursor.execute('''
                    INSERT INTO order_items (order_id, product_id, quantity, unit_price, subtotal)
                    VALUES (?, ?, ?, ?, ?)
                ''', (order_id, item['product_id'], item['quantity'], unit_price, subtotal))
                
                # Уменьшение количества товара на складе
                self.cursor.execute('''
                    UPDATE products SET quantity = quantity - ? WHERE product_id = ?
                ''', (item['quantity'], item['product_id']))
                
                # Логирование движения товара
                self.cursor.execute('''
                    INSERT INTO inventory_log (product_id, action, quantity_change, reason)
                    VALUES (?, ?, ?, ?)
                ''', (item['product_id'], 'ПРОДАЖА', -item['quantity'], f'Заказ #{order_id}'))
            
            self.connection.commit()
            print(f"✓ Заказ #{order_id} создан (сумма: {total_amount} руб.)")
            return order_id
            
        except Exception as e:
            print(f"✗ Ошибка при создании заказа: {e}")
            return None
    
    def get_order(self, order_id: int) -> Optional[Dict]:
        try:
            self.cursor.execute('SELECT * FROM orders WHERE order_id = ?', (order_id,))
            row = self.cursor.fetchone()
            
            if not row:
                return None
            
            order = {
                'order_id': row[0],
                'customer_id': row[1],
                'order_date': row[2],
                'status': row[3],
                'total_amount': row[4],
                'created_at': row[5],
                'updated_at': row[6],
                'items': []
            }
            
            # Получение товаров заказа
            self.cursor.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,))
            items = self.cursor.fetchall()
            
            for item in items:
                product = self.get_product(item[2])
                order['items'].append({
                    'item_id': item[0],
                    'product_name': product['product_name'] if product else 'N/A',
                    'quantity': item[3],
                    'unit_price': item[4],
                    'subtotal': item[5]
                })
            
            return order
        except Exception as e:
            print(f"✗ Ошибка при получении заказа: {e}")
            return None
    
    def get_all_orders(self) -> List[Dict]:
        try:
            self.cursor.execute('SELECT order_id FROM orders ORDER BY order_id DESC')
            order_ids = self.cursor.fetchall()
            
            orders = []
            for order_id in order_ids:
                order = self.get_order(order_id[0])
                if order:
                    orders.append(order)
            
            return orders
        except Exception as e:
            print(f"✗ Ошибка при получении заказов: {e}")
            return []
    
    def update_order_status(self, order_id: int, status: str) -> bool:
        valid_statuses = ['Обработка', 'Отправлен', 'Доставлен', 'Отменен']
        
        if status not in valid_statuses:
            print(f"✗ Некорректный статус. Допустимые: {', '.join(valid_statuses)}")
            return False
        
        try:
            order = self.get_order(order_id)
            if not order:
                print(f"✗ Заказ ID {order_id} не найден")
                return False
            
            self.cursor.execute('''
                UPDATE orders SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE order_id = ?
            ''', (status, order_id))
            
            self.connection.commit()
            print(f"✓ Статус заказа #{order_id} изменен на '{status}'")
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при обновлении статуса: {e}")
            return False
    
    def cancel_order(self, order_id: int) -> bool:
        try:
            order = self.get_order(order_id)
            if not order:
                print(f"✗ Заказ ID {order_id} не найден")
                return False
            
            if order['status'] == 'Отменен':
                print("✗ Заказ уже отменен")
                return False
            
            # Возврат товаров на склад
            for item in order['items']:
                self.cursor.execute('''
                    SELECT product_id FROM products WHERE product_name = ?
                ''', (item['product_name'],))
                
                product_id = self.cursor.fetchone()
                if product_id:
                    self.cursor.execute('''
                        UPDATE products SET quantity = quantity + ? WHERE product_id = ?
                    ''', (item['quantity'], product_id[0]))
                    
                    # Логирование возврата
                    self.cursor.execute('''
                        INSERT INTO inventory_log (product_id, action, quantity_change, reason)
                        VALUES (?, ?, ?, ?)
                    ''', (product_id[0], 'ВОЗВРАТ', item['quantity'], f'Отмена заказа #{order_id}'))
            
            self.update_order_status(order_id, 'Отменен')
            self.connection.commit()
            return True
            
        except Exception as e:
            print(f"✗ Ошибка при отмене заказа: {e}")
            return False
    
    # ============= АНАЛИТИКА И ОТЧЕТЫ =============
    
    def get_inventory_report(self) -> List[Dict]:
        try:
            products = self.get_all_products()
            
            report = []
            for product in products:
                self.cursor.execute('''
                    SELECT SUM(quantity_change) FROM inventory_log WHERE product_id = ?
                ''', (product['product_id'],))
                
                result = self.cursor.fetchone()
                total_movements = result[0] if result[0] else 0
                
                report.append({
                    'product_id': product['product_id'],
                    'product_name': product['product_name'],
                    'price': product['price'],
                    'current_quantity': product['quantity'],
                    'category': product['category']
                })
            
            return report
        except Exception as e:
            print(f"✗ Ошибка при получении отчета: {e}")
            return []
    
    def get_sales_report(self) -> Dict:
        try:
            self.cursor.execute('SELECT COUNT(*), SUM(total_amount) FROM orders WHERE status != "Отменен"')
            result = self.cursor.fetchone()
            
            total_orders = result[0] if result[0] else 0
            total_revenue = result[1] if result[1] else 0
            
            self.cursor.execute('''
                SELECT status, COUNT(*) FROM orders GROUP BY status
            ''')
            
            status_breakdown = {}
            for row in self.cursor.fetchall():
                status_breakdown[row[0]] = row[1]
            
            return {
                'total_orders': total_orders,
                'total_revenue': total_revenue,
                'average_order': total_revenue / total_orders if total_orders > 0 else 0,
                'status_breakdown': status_breakdown
            }
        except Exception as e:
            print(f"✗ Ошибка при получении отчета: {e}")
            return {}
    
    def print_inventory_report(self):
        """Вывод отчета по складским запасам"""
        report = self.get_inventory_report()
        
        print("\n" + "="*80)
        print("ОТЧЕТ ПО СКЛАДСКИМ ЗАПАСАМ".center(80))
        print("="*80)
        print(f"{'ID':<5} {'Название':<30} {'Цена':<10} {'Кол-во':<10} {'Категория':<15}")
        print("-"*80)
        
        for item in report:
            print(f"{item['product_id']:<5} {item['product_name']:<30} "
                  f"{item['price']:<10.2f} {item['current_quantity']:<10} {item['category'] or 'N/A':<15}")
        
        print("="*80 + "\n")
    
    def print_sales_report(self):
        """Вывод отчета по продажам"""
        report = self.get_sales_report()
        
        print("\n" + "="*80)
        print("ОТЧЕТ ПО ПРОДАЖАМ".center(80))
        print("="*80)
        print(f"Всего заказов: {report['total_orders']}")
        print(f"Общая выручка: {report['total_revenue']:.2f} руб.")
        print(f"Средний размер заказа: {report['average_order']:.2f} руб.")
        print("\nРаспределение по статусам:")
        
        for status, count in report['status_breakdown'].items():
            print(f"  {status}: {count}")
        
        print("="*80 + "\n")
    
    def save_to_json(self, filename: str = "database_backup.json") -> bool:
        try:
            backup_data = {
                'products': self.get_all_products(),
                'customers': self.get_all_customers(),
                'orders': self.get_all_orders(),
                'export_date': datetime.now().isoformat()
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, ensure_ascii=False, indent=2)
            
            print(f"✓ Данные сохранены в {filename}")
            return True
        except Exception as e:
            print(f"✗ Ошибка при сохранении в JSON: {e}")
            return False