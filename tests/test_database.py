"""
Модульные тесты для системы управления заказами
"""
import pytest
import os
import sys

# Добавляем src в path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from database import OrderManagementDB


class TestOrderManagementDB:
    """Класс для тестирования класса OrderManagementDB"""
    
    @pytest.fixture
    def db(self):
        """Фикстура для создания тестовой БД"""
        test_db = OrderManagementDB("test_database.db")
        yield test_db
        test_db.disconnect()
        
        if os.path.exists("test_database.db"):
            os.remove("test_database.db")
    
    # ============= ТЕСТЫ ТОВАРОВ =============
    
    def test_add_product(self, db):
        """Тест добавления товара"""
        result = db.add_product(
            name="Тестовый товар",
            price=100.0,
            quantity=10,
            sku="SKU001",
            category="Тестовая категория"
        )
        assert result == True
        
        product = db.get_product(1)
        assert product is not None
        assert product['product_name'] == "Тестовый товар"
        assert product['price'] == 100.0
        assert product['quantity'] == 10
    
    def test_add_duplicate_product(self, db):
        """Тест на добавление дублирующегося товара"""
        db.add_product("Товар 1", 100.0, 10)
        result = db.add_product("Товар 1", 200.0, 20)
        assert result == False
    
    def test_get_nonexistent_product(self, db):
        """Тест получения несуществующего товара"""
        product = db.get_product(999)
        assert product is None
    
    def test_get_all_products(self, db):
        """Тест получения всех товаров"""
        db.add_product("Товар 1", 100.0, 10)
        db.add_product("Товар 2", 200.0, 20)
        
        products = db.get_all_products()
        assert len(products) == 2
        assert products[0]['product_name'] == "Товар 1"
        assert products[1]['product_name'] == "Товар 2"
    
    def test_update_product(self, db):
        """Тест обновления товара"""
        db.add_product("Товар 1", 100.0, 10)
        result = db.update_product(1, name="Обновленный товар", price=150.0)
        assert result == True
        
        product = db.get_product(1)
        assert product['product_name'] == "Обновленный товар"
        assert product['price'] == 150.0
    
    def test_delete_product(self, db):
        """Тест удаления товара"""
        db.add_product("Товар 1", 100.0, 10)
        result = db.delete_product(1)
        assert result == True
        
        product = db.get_product(1)
        assert product is None
    
    def test_delete_nonexistent_product(self, db):
        """Тест удаления несуществующего товара"""
        result = db.delete_product(999)
        assert result == False
    
    # ============= ТЕСТЫ КЛИЕНТОВ =============
    
    def test_add_customer(self, db):
        """Тест добавления клиента"""
        result = db.add_customer(
            name="Иван Петров",
            email="ivan@example.com",
            phone="+7-900-123-45-67",
            city="Москва"
        )
        assert result == True
        
        customer = db.get_customer(1)
        assert customer is not None
        assert customer['customer_name'] == "Иван Петров"
        assert customer['email'] == "ivan@example.com"
    
    def test_add_customer_without_email(self, db):
        """Тест добавления клиента без email"""
        result = db.add_customer(name="Петр Иванов")
        assert result == True
        
        customer = db.get_customer(1)
        assert customer['email'] is None
    
    def test_add_duplicate_customer_email(self, db):
        """Тест на дублирование email"""
        db.add_customer("Клиент 1", email="test@example.com")
        result = db.add_customer("Клиент 2", email="test@example.com")
        assert result == False
    
    def test_get_all_customers(self, db):
        """Тест получения всех клиентов"""
        db.add_customer("Клиент 1")
        db.add_customer("Клиент 2")
        
        customers = db.get_all_customers()
        assert len(customers) == 2
    
    def test_update_customer(self, db):
        """Тест обновления данных клиента"""
        db.add_customer("Клиент 1", email="old@example.com")
        result = db.update_customer(1, name="Обновленный клиент")
        assert result == True
        
        customer = db.get_customer(1)
        assert customer['customer_name'] == "Обновленный клиент"
    
    def test_delete_customer(self, db):
        """Тест удаления клиента"""
        db.add_customer("Клиент 1")
        result = db.delete_customer(1)
        assert result == True
        
        customer = db.get_customer(1)
        assert customer is None
    
    # ============= ТЕСТЫ ЗАКАЗОВ =============
    
    def test_create_order(self, db):
        """Тест создания заказа"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        
        items = [{'product_id': 1, 'quantity': 2}]
        order_id = db.create_order(1, items)
        
        assert order_id is not None
        assert order_id == 1
        
        order = db.get_order(order_id)
        assert order is not None
        assert order['total_amount'] == 200.0
        assert len(order['items']) == 1
    
    def test_create_order_with_nonexistent_customer(self, db):
        """Тест создания заказа для несуществующего клиента"""
        db.add_product("Товар 1", 100.0, 10)
        items = [{'product_id': 1, 'quantity': 1}]
        order_id = db.create_order(999, items)
        assert order_id is None
    
    def test_create_order_insufficient_stock(self, db):
        """Тест создания заказа при недостатке товара"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 5)
        
        items = [{'product_id': 1, 'quantity': 10}]
        order_id = db.create_order(1, items)
        assert order_id is None
    
    def test_get_all_orders(self, db):
        """Тест получения всех заказов"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        
        db.create_order(1, [{'product_id': 1, 'quantity': 2}])
        db.create_order(1, [{'product_id': 1, 'quantity': 1}])
        
        orders = db.get_all_orders()
        assert len(orders) == 2
    
    def test_update_order_status(self, db):
        """Тест обновления статуса заказа"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        order_id = db.create_order(1, [{'product_id': 1, 'quantity': 1}])
        
        result = db.update_order_status(order_id, "Отправлен")
        assert result == True
        
        order = db.get_order(order_id)
        assert order['status'] == "Отправлен"
    
    def test_update_order_invalid_status(self, db):
        """Тест обновления заказа с неверным статусом"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        order_id = db.create_order(1, [{'product_id': 1, 'quantity': 1}])
        
        result = db.update_order_status(order_id, "Неверный статус")
        assert result == False
    
    def test_cancel_order(self, db):
        """Тест отмены заказа"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        order_id = db.create_order(1, [{'product_id': 1, 'quantity': 2}])
        
        product = db.get_product(1)
        assert product['quantity'] == 8
        
        result = db.cancel_order(order_id)
        assert result == True
        
        product = db.get_product(1)
        assert product['quantity'] == 10
    
    # ============= ТЕСТЫ АНАЛИТИКИ =============
    
    def test_get_inventory_report(self, db):
        """Тест получения отчета по товарам"""
        db.add_product("Товар 1", 100.0, 10)
        db.add_product("Товар 2", 200.0, 5)
        
        report = db.get_inventory_report()
        assert len(report) == 2
        assert report[0]['product_name'] == "Товар 1"
        assert report[0]['current_quantity'] == 10
    
    def test_get_sales_report(self, db):
        """Тест получения отчета по продажам"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        
        db.create_order(1, [{'product_id': 1, 'quantity': 2}])
        db.create_order(1, [{'product_id': 1, 'quantity': 1}])
        
        report = db.get_sales_report()
        assert report['total_orders'] == 2
        assert report['total_revenue'] == 300.0
    
    def test_save_to_json(self, db):
        """Тест сохранения данных в JSON"""
        db.add_customer("Клиент 1")
        db.add_product("Товар 1", 100.0, 10)
        
        result = db.save_to_json("test_backup.json")
        assert result == True
        assert os.path.exists("test_backup.json")
        
        if os.path.exists("test_backup.json"):
            os.remove("test_backup.json")


class TestIntegration:
    """Интеграционные тесты"""
    
    @pytest.fixture
    def db(self):
        """Фикстура для интеграционных тестов"""
        test_db = OrderManagementDB("test_integration.db")
        yield test_db
        test_db.disconnect()
        
        if os.path.exists("test_integration.db"):
            os.remove("test_integration.db")
    
    def test_complete_order_flow(self, db):
        """Тест полного процесса заказа"""
        # 1. Добавляем товары
        db.add_product("Ноутбук", 50000.0, 5, category="Электроника")
        db.add_product("Мышка", 1500.0, 20, category="Аксессуары")
        
        # 2. Добавляем клиента
        db.add_customer("Александр Сидоров", email="alex@example.com", city="Санкт-Петербург")
        
        # 3. Создаем заказ
        items = [
            {'product_id': 1, 'quantity': 1},
            {'product_id': 2, 'quantity': 2}
        ]
        order_id = db.create_order(1, items)
        assert order_id == 1
        
        # 4. Проверяем заказ
        order = db.get_order(order_id)
        assert order['total_amount'] == 53000.0
        assert order['status'] == "Обработка"
        
        # 5. Обновляем статус
        db.update_order_status(order_id, "Отправлен")
        order = db.get_order(order_id)
        assert order['status'] == "Отправлен"
        
        # 6. Проверяем складские запасы
        product1 = db.get_product(1)
        product2 = db.get_product(2)
        assert product1['quantity'] == 4
        assert product2['quantity'] == 18
    
    def test_multiple_customers_multiple_orders(self, db):
        """Тест работы с несколькими клиентами и заказами"""
        # Подготовка
        db.add_product("Товар A", 100.0, 50)
        db.add_product("Товар B", 200.0, 30)
        
        db.add_customer("Клиент 1")
        db.add_customer("Клиент 2")
        db.add_customer("Клиент 3")
        
        # Заказы
        db.create_order(1, [{'product_id': 1, 'quantity': 5}])
        db.create_order(2, [{'product_id': 2, 'quantity': 3}])
        db.create_order(3, [{'product_id': 1, 'quantity': 2}, {'product_id': 2, 'quantity': 1}])
        
        # Проверка
        orders = db.get_all_orders()
        assert len(orders) == 3
        
        report = db.get_sales_report()
        assert report['total_orders'] == 3
        assert report['total_revenue'] == 1700.0