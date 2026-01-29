"""
Интерфейс командной строки для системы управления заказами
"""
import sys
from database import OrderManagementDB
from datetime import datetime

class OrderSystemCLI:
    """Класс для взаимодействия с системой через командную строку"""
    
    def __init__(self):
        """Инициализация CLI"""
        self.db = OrderManagementDB()
        self.running = True
    
    def display_menu(self):
        """Отображение главного меню"""
        print("\n" + "="*60)
        print("СИСТЕМА УПРАВЛЕНИЯ ЗАКА��АМИ И СКЛАДСКИМИ ЗАПАСАМИ".center(60))
        print("="*60)
        print("""
1.  Управление товарами
    1.1 - Добавить ��овар
    1.2 - Просмотреть товар
    1.3 - Просмотреть все товары
    1.4 - Обновить товар
    1.5 - Удалить товар

2.  Управление клиентами
    2.1 - Добавить клиента
    2.2 - Просмотреть клиента
    2.3 - Просмотреть всех клиентов
    2.4 - Обновить клиента
    2.5 - Удалить клиента

3.  Управление заказами
    3.1 - Создать заказ
    3.2 - Просмотреть заказ
    3.3 - Просмотреть все заказы
    3.4 - Изменить статус заказа
    3.5 - Отменить заказ

4.  Отчеты и аналитика
    4.1 - Отчет по складским запасам
    4.2 - Отчет по продажам
    4.3 - Сохранить данные в JSON

0.  Выход

Введите команду: """)
    
    def input_product_data(self) -> dict:
        """Ввод данных о товаре"""
        print("\n--- Добавление товара ---")
        
        name = input("Название товара: ").strip()
        if not name:
            print("✗ Название не может быть пустым")
            return None
        
        try:
            price = float(input("Цена товара (руб.): "))
            quantity = int(input("Количество на складе: "))
        except ValueError:
            print("✗ Ошибка: неверный формат числа")
            return None
        
        sku = input("Артикул (опционально): ").strip() or None
        category = input("Категория (опционально): ").strip() or None
        description = input("Описание (опционально): ").strip() or None
        
        return {
            'name': name,
            'price': price,
            'quantity': quantity,
            'sku': sku,
            'category': category,
            'description': description
        }
    
    def input_customer_data(self) -> dict:
        """Ввод данных о клиенте"""
        print("\n--- Добавление клиента ---")
        
        name = input("Имя клиента: ").strip()
        if not name:
            print("✗ Имя не может быть пустым")
            return None
        
        email = input("Email (опционально): ").strip() or None
        phone = input("Телефон (опционально): ").strip() or None
        address = input("Адрес (опционально): ").strip() or None
        city = input("Город (опционально): ").strip() or None
        postal_code = input("Почтовый индекс (опционально): ").strip() or None
        
        return {
            'name': name,
            'email': email,
            'phone': phone,
            'address': address,
            'city': city,
            'postal_code': postal_code
        }
    
    def handle_products(self, command: str):
        """Обработка команд для управления товарами"""
        
        if command == "1.1":  # Добавить товар
            data = self.input_product_data()
            if data:
                self.db.add_product(**data)
        
        elif command == "1.2":  # Просмотреть товар
            try:
                product_id = int(input("Введите ID товара: "))
                product = self.db.get_product(product_id)
                
                if product:
                    self._print_product_info(product)
                else:
                    print(f"✗ Товар с ID {product_id} не найден")
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "1.3":  # Просмотреть все товары
            products = self.db.get_all_products()
            
            if products:
                print("\n" + "="*100)
                print(f"{'ID':<5} {'Название':<25} {'Описание':<25} {'Цена':<10} {'Кол-во':<8} {'Артикул':<12}")
                print("-"*100)
                
                for product in products:
                    desc = (product['description'][:20] + '...') if product['description'] else 'N/A'
                    print(f"{product['product_id']:<5} {product['product_name']:<25} {desc:<25} "
                          f"{product['price']:<10.2f} {product['quantity']:<8} {product['sku'] or 'N/A':<12}")
                
                print("="*100 + "\n")
            else:
                print("✗ Товаров не найдено")
        
        elif command == "1.4":  # Обновить товар
            try:
                product_id = int(input("Введите ID товара для обновления: "))
                product = self.db.get_product(product_id)
                
                if not product:
                    print(f"✗ Товар с ID {product_id} не найден")
                    return
                
                print(f"Текущие данные: {product['product_name']} ({product['price']} руб., {product['quantity']} шт.)")
                print("Оставьте поле пустым, чтобы не изменять значение")
                
                updates = {}
                
                new_name = input("Новое название (опционально): ").strip()
                if new_name:
                    updates['name'] = new_name
                
                new_price = input("Новая цена (опционально): ").strip()
                if new_price:
                    try:
                        updates['price'] = float(new_price)
                    except ValueError:
                        print("✗ Ошибка: неверный формат цены")
                        return
                
                new_quantity = input("Новое количество (опционально): ").strip()
                if new_quantity:
                    try:
                        updates['quantity'] = int(new_quantity)
                    except ValueError:
                        print("✗ Ошибка: неверный формат количества")
                        return
                
                if updates:
                    self.db.update_product(product_id, **updates)
                else:
                    print("✗ Не было внесено никаких изменений")
            
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "1.5":  # Удалить товар
            try:
                product_id = int(input("Введите ID товара для удаления: "))
                product = self.db.get_product(product_id)
                
                if product:
                    confirm = input(f"Вы уверены, что хотите удалить '{product['product_name']}'? (да/нет): ")
                    if confirm.lower() in ['да', 'yes', 'y']:
                        self.db.delete_product(product_id)
                    else:
                        print("✗ Операция отменена")
                else:
                    print(f"✗ Товар с ID {product_id} не найден")
            
            except ValueError:
                print("✗ ID должен быть числом")
    
    def handle_customers(self, command: str):
        """Обработка команд для управления клиентами"""
        
        if command == "2.1":  # Добавить клиента
            data = self.input_customer_data()
            if data:
                self.db.add_customer(**data)
        
        elif command == "2.2":  # Просмотреть клиента
            try:
                customer_id = int(input("Введите ID клиента: "))
                customer = self.db.get_customer(customer_id)
                
                if customer:
                    self._print_customer_info(customer)
                else:
                    print(f"✗ Клиент с ID {customer_id} не найден")
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "2.3":  # Просмотреть всех клиентов
            customers = self.db.get_all_customers()
            
            if customers:
                print("\n" + "="*100)
                print(f"{'ID':<5} {'Имя':<20} {'Email':<25} {'Телефон':<15} {'Город':<15}")
                print("-"*100)
                
                for customer in customers:
                    print(f"{customer['customer_id']:<5} {customer['customer_name']:<20} "
                          f"{customer['email'] or 'N/A':<25} {customer['phone'] or 'N/A':<15} "
                          f"{customer['city'] or 'N/A':<15}")
                
                print("="*100 + "\n")
            else:
                print("✗ Клиентов не найдено")
        
        elif command == "2.4":  # Обновить клиента
            try:
                customer_id = int(input("Введите ID клиента для обновления: "))
                customer = self.db.get_customer(customer_id)
                
                if not customer:
                    print(f"✗ Клиент с ID {customer_id} не найден")
                    return
                
                print(f"Текущие данные: {customer['customer_name']}")
                
                updates = {}
                
                new_name = input("Новое имя (опционально): ").strip()
                if new_name:
                    updates['name'] = new_name
                
                new_email = input("Новый email (опционально): ").strip()
                if new_email:
                    updates['email'] = new_email
                
                new_phone = input("Новый телефон (опционально): ").strip()
                if new_phone:
                    updates['phone'] = new_phone
                
                if updates:
                    self.db.update_customer(customer_id, **updates)
                else:
                    print("✗ Не было внесено никаких изменений")
            
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "2.5":  # Удалить клиента
            try:
                customer_id = int(input("Введите ID клиента для удаления: "))
                customer = self.db.get_customer(customer_id)
                
                if customer:
                    confirm = input(f"Вы уверены, что хотите удалить '{customer['customer_name']}'? (да/нет): ")
                    if confirm.lower() in ['да', 'yes', 'y']:
                        self.db.delete_customer(customer_id)
                    else:
                        print("✗ Операция отменена")
                else:
                    print(f"✗ Клиент с ID {customer_id} не найден")
            
            except ValueError:
                print("✗ ID должен быть числом")
    
    def handle_orders(self, command: str):
        """Обработка команд для управления заказами"""
        
        if command == "3.1":  # Создать заказ
            try:
                customer_id = int(input("Введите ID клиента: "))
                customer = self.db.get_customer(customer_id)
                
                if not customer:
                    print(f"✗ Клиент с ID {customer_id} не найден")
                    return
                
                print(f"\nКлиент: {customer['customer_name']}")
                
                items = []
                while True:
                    try:
                        product_id = int(input("\nВведите ID товара (или 0 для завершения): "))
                        if product_id == 0:
                            break
                        
                        product = self.db.get_product(product_id)
                        if not product:
                            print(f"✗ Товар с ID {product_id} не найден")
                            continue
                        
                        quantity = int(input(f"Количество (доступно: {product['quantity']}): "))
                        
                        if quantity > product['quantity']:
                            print(f"✗ Недостаточно товара. На складе: {product['quantity']}")
                            continue
                        
                        if quantity > 0:
                            items.append({'product_id': product_id, 'quantity': quantity})
                            print(f"✓ Добавлено: {product['product_name']} x {quantity}")
                    
                    except ValueError:
                        print("✗ Неверный ввод")
                
                if items:
                    order_id = self.db.create_order(customer_id, items)
                    if order_id:
                        order = self.db.get_order(order_id)
                        self._print_order_info(order)
                else:
                    print("✗ Заказ пуст")
            
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "3.2":  # Просмотреть заказ
            try:
                order_id = int(input("Введите ID заказа: "))
                order = self.db.get_order(order_id)
                
                if order:
                    self._print_order_info(order)
                else:
                    print(f"✗ Заказ с ID {order_id} не найден")
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "3.3":  # Просмотреть все заказы
            orders = self.db.get_all_orders()
            
            if orders:
                print("\n" + "="*100)
                print(f"{'ID':<6} {'Клиент ID':<12} {'Статус':<12} {'Сумма':<12} {'Дата':<20}")
                print("-"*100)
                
                for order in orders:
                    customer = self.db.get_customer(order['customer_id'])
                    customer_name = customer['customer_name'] if customer else 'Unknown'
                    
                    print(f"{order['order_id']:<6} {order['customer_id']:<12} {order['status']:<12} "
                          f"{order['total_amount']:<12.2f} {order['order_date']:<20}")
                
                print("="*100 + "\n")
            else:
                print("✗ Заказов не найдено")
        
        elif command == "3.4":  # Изменить статус
            try:
                order_id = int(input("Введите ID заказа: "))
                order = self.db.get_order(order_id)
                
                if not order:
                    print(f"✗ Заказ с ID {order_id} не найден")
                    return
                
                print(f"Текущий статус: {order['status']}")
                print("Допустимые статусы: Обработка, Отправлен, Доставлен, Отменен")
                
                new_status = input("Введите новый статус: ").strip()
                self.db.update_order_status(order_id, new_status)
            
            except ValueError:
                print("✗ ID должен быть числом")
        
        elif command == "3.5":  # Отменить заказ
            try:
                order_id = int(input("Введите ID заказа для отмены: "))
                order = self.db.get_order(order_id)
                
                if order:
                    confirm = input(f"Вы уверены, что хотите отменить заказ #{order_id}? (да/нет): ")
                    if confirm.lower() in ['да', 'yes', 'y']:
                        self.db.cancel_order(order_id)
                    else:
                        print("✗ Операция отменена")
                else:
                    print(f"✗ Заказ с ID {order_id} не найден")
            
            except ValueError:
                print("✗ ID должен быть числом")
    
    def handle_reports(self, command: str):
        """Обработка команд для отчетов"""
        
        if command == "4.1":
            self.db.print_inventory_report()
        
        elif command == "4.2":
            self.db.print_sales_report()
        
        elif command == "4.3":
            filename = input("Введите имя файла для сохранения (или Enter для стандартного имени): ").strip()
            if not filename:
                filename = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            self.db.save_to_json(filename)
    
    @staticmethod
    def _print_product_info(product: dict):
        """Красивый вывод информации о товаре"""
        print("\n" + "="*60)
        print("ИНФОРМАЦИЯ О ТОВАРЕ".center(60))
        print("="*60)
        print(f"ID: {product['product_id']}")
        print(f"Название: {product['product_name']}")
        print(f"Описание: {product['description'] or 'N/A'}")
        print(f"Цена: {product['price']:.2f} руб.")
        print(f"На складе: {product['quantity']} шт.")
        print(f"Артикул: {product['sku'] or 'N/A'}")
        print(f"Категория: {product['category'] or 'N/A'}")
        print(f"Создано: {product['created_at']}")
        print("="*60 + "\n")
    
    @staticmethod
    def _print_customer_info(customer: dict):
        """Красивый вывод информации о клиенте"""
        print("\n" + "="*60)
        print("ИНФОРМАЦИЯ О КЛИЕНТЕ".center(60))
        print("="*60)
        print(f"ID: {customer['customer_id']}")
        print(f"Имя: {customer['customer_name']}")
        print(f"Email: {customer['email'] or 'N/A'}")
        print(f"Телефон: {customer['phone'] or 'N/A'}")
        print(f"Адрес: {customer['address'] or 'N/A'}")
        print(f"Город: {customer['city'] or 'N/A'}")
        print(f"Почтовый индекс: {customer['postal_code'] or 'N/A'}")
        print(f"Создано: {customer['created_at']}")
        print("="*60 + "\n")
    
    @staticmethod
    def _print_order_info(order: dict):
        """Красивый вывод информации о заказе"""
        print("\n" + "="*80)
        print("ИНФОРМАЦИЯ О ЗАКАЗЕ".center(80))
        print("="*80)
        print(f"ID заказа: {order['order_id']}")
        print(f"ID клиента: {order['customer_id']}")
        print(f"Дата заказа: {order['order_date']}")
        print(f"Статус: {order['status']}")
        print(f"\n{'Товар':<30} {'Кол-во':<10} {'Цена':<12} {'Сумма':<12}")
        print("-"*80)
        
        for item in order['items']:
            print(f"{item['product_name']:<30} {item['quantity']:<10} "
                  f"{item['unit_price']:<12.2f} {item['subtotal']:<12.2f}")
        
        print("-"*80)
        print(f"ИТОГО: {order['total_amount']:.2f} руб.")
        print("="*80 + "\n")
    
    def run(self):
        """Основной цикл приложения"""
        print("\n╔════════════════════════════════════════════════════════════╗")
        print("║  Добро пожаловать в СИСТЕМУ УПРАВЛЕНИЯ ЗАКАЗАМИ И СКЛАДОМ  ║")
        print("║  Разработчик: Владимир Новиков                            ║")
        print("╚════════════════════════════════════════════════════════════╝")
        
        while self.running:
            self.display_menu()
            
            command = input().strip()
            
            try:
                if command == "0":
                    confirm = input("Вы уверены, что хотите выйти? (да/нет): ")
                    if confirm.lower() in ['да', 'yes', 'y']:
                        self.db.disconnect()
                        print("\n✓ Спасибо за использование системы. До свидания!\n")
                        self.running = False
                
                elif command.startswith("1"):
                    self.handle_products(command)
                
                elif command.startswith("2"):
                    self.handle_customers(command)
                
                elif command.startswith("3"):
                    self.handle_orders(command)
                
                elif command.startswith("4"):
                    self.handle_reports(command)
                
                else:
                    print("✗ Неизвестная команда. Попробуйте еще раз.")
            
            except KeyboardInterrupt:
                print("\n\n✗ Операция отменена пользователем")
            except Exception as e:
                print(f"\n✗ Непредвиденная ошибка: {e}")


def main():
    """Точка входа в приложение"""
    cli = OrderSystemCLI()
    cli.run()


if __name__ == "__main__":
    main()