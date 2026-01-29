"""
Тесты для интерфейса командной строки
"""
import pytest
import os
import sys
from io import StringIO

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from cli import OrderSystemCLI
from database import OrderManagementDB


class TestOrderSystemCLI:
    """Тесты для CLI"""
    
    @pytest.fixture
    def cli(self):
        """Фикстура для создания CLI с тестовой БД"""
        cli = OrderSystemCLI()
        cli.db = OrderManagementDB("test_cli.db")
        yield cli
        cli.db.disconnect()
        
        if os.path.exists("test_cli.db"):
            os.remove("test_cli.db")
    
    def test_cli_initialization(self, cli):
        """Тест инициализации CLI"""
        assert cli.running == True
        assert cli.db is not None
    
    def test_print_product_info(self, cli):
        """Тест вывода информации о товаре"""
        cli.db.add_product("Тестовый товар", 100.0, 10)
        product = cli.db.get_product(1)
        
        captured_output = StringIO()
        sys.stdout = captured_output
        
        cli._print_product_info(product)
        
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()
        
        assert "Тестовый товар" in output
        assert "100" in output
    
    def test_print_customer_info(self, cli):
        """Тест вывода информации о клиенте"""
        cli.db.add_customer("Тестовый клиент", email="test@example.com")
        customer = cli.db.get_customer(1)
        
        captured_output = StringIO()
        sys.stdout = captured_output
        
        cli._print_customer_info(customer)
        
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()
        
        assert "Тестовый клиент" in output
        assert "test@example.com" in output
    
    def test_print_order_info(self, cli):
        """Т��ст вывода информации о заказе"""
        cli.db.add_customer("Клиент")
        cli.db.add_product("Товар", 100.0, 10)
        order_id = cli.db.create_order(1, [{'product_id': 1, 'quantity': 2}])
        order = cli.db.get_order(order_id)
        
        captured_output = StringIO()
        sys.stdout = captured_output
        
        cli._print_order_info(order)
        
        sys.stdout = sys.__stdout__
        output = captured_output.getvalue()
        
        assert "Товар" in output
        assert "200" in output