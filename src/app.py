"""
Flask приложение для REST API системы управления заказами
"""
from flask import Flask, request, jsonify
from datetime import datetime
import time
from functools import wraps
from prometheus_client import Counter, Histogram, generate_latest

from database import OrderManagementDB

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False
app.config['JSON_SORT_KEYS'] = False

db_manager = OrderManagementDB()

# Метрики
request_count = Counter('order_requests_total', 'Total requests', ['method', 'endpoint'])
request_duration = Histogram('order_request_duration_seconds', 'Request duration', ['method', 'endpoint'])
orders_created = Counter('orders_created_total', 'Total orders created')
products_added = Counter('products_added_total', 'Total products added')

def track_metrics(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        start_time = time.time()
        endpoint = request.path
        method = request.method
        
        try:
            result = f(*args, **kwargs)
            return result
        finally:
            duration = time.time() - start_time
            request_count.labels(method=method, endpoint=endpoint).inc()
            request_duration.labels(method=method, endpoint=endpoint).observe(duration)
    
    return decorated

# ============= HEALTH & METRICS =============

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Order Management System'
    }), 200

@app.route('/metrics', methods=['GET'])
def metrics():
    return generate_latest(), 200

# ============= PRODUCTS =============

@app.route('/api/products', methods=['GET'])
@track_metrics
def get_products():
    try:
        products = db_manager.get_all_products()
        return jsonify({
            'success': True,
            'data': products,
            'count': len(products)
        }), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
@track_metrics
def get_product(product_id):
    try:
        product = db_manager.get_product(product_id)
        if not product:
            return jsonify({'success': False, 'error': f'Товар {product_id} не найден'}), 404
        return jsonify({'success': True, 'data': product}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products', methods=['POST'])
@track_metrics
def create_product():
    try:
        data = request.get_json()
        if not data or 'product_name' not in data or 'price' not in data:
            return jsonify({'success': False, 'error': 'Required: product_name, price'}), 400
        
        result = db_manager.add_product(
            name=data.get('product_name'),
            price=float(data.get('price')),
            quantity=int(data.get('quantity', 0)),
            sku=data.get('sku'),
            category=data.get('category'),
            description=data.get('description')
        )
        
        if result:
            products_added.inc()
            product = db_manager.get_product(db_manager.cursor.lastrowid)
            return jsonify({'success': True, 'message': 'Товар создан', 'data': product}), 201
        return jsonify({'success': False, 'error': 'Error creating product'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['PUT'])
@track_metrics
def update_product(product_id):
    try:
        data = request.get_json()
        product = db_manager.get_product(product_id)
        if not product:
            return jsonify({'success': False, 'error': f'Товар {product_id} не найден'}), 404
        
        updates = {}
        if 'product_name' in data:
            updates['name'] = data['product_name']
        if 'price' in data:
            updates['price'] = float(data['price'])
        if 'quantity' in data:
            updates['quantity'] = int(data['quantity'])
        if 'sku' in data:
            updates['sku'] = data['sku']
        if 'category' in data:
            updates['category'] = data['category']
        if 'description' in data:
            updates['description'] = data['description']
        
        if updates:
            result = db_manager.update_product(product_id, **updates)
            if result:
                updated_product = db_manager.get_product(product_id)
                return jsonify({'success': True, 'message': 'Updated', 'data': updated_product}), 200
        
        return jsonify({'success': False, 'error': 'No fields to update'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
@track_metrics
def delete_product(product_id):
    try:
        product = db_manager.get_product(product_id)
        if not product:
            return jsonify({'success': False, 'error': f'Товар {product_id} не найден'}), 404
        
        result = db_manager.delete_product(product_id)
        if result:
            return jsonify({'success': True, 'message': f"Товар удален"}), 200
        return jsonify({'success': False, 'error': 'Error deleting product'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============= CUSTOMERS =============

@app.route('/api/customers', methods=['GET'])
@track_metrics
def get_customers():
    try:
        customers = db_manager.get_all_customers()
        return jsonify({'success': True, 'data': customers, 'count': len(customers)}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['GET'])
@track_metrics
def get_customer(customer_id):
    try:
        customer = db_manager.get_customer(customer_id)
        if not customer:
            return jsonify({'success': False, 'error': f'Клиент {customer_id} не найден'}), 404
        return jsonify({'success': True, 'data': customer}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/customers', methods=['POST'])
@track_metrics
def create_customer():
    try:
        data = request.get_json()
        if not data or 'customer_name' not in data:
            return jsonify({'success': False, 'error': 'Required: customer_name'}), 400
        
        result = db_manager.add_customer(
            name=data.get('customer_name'),
            email=data.get('email'),
            phone=data.get('phone'),
            address=data.get('address'),
            city=data.get('city'),
            postal_code=data.get('postal_code')
        )
        
        if result:
            customer = db_manager.get_customer(db_manager.cursor.lastrowid)
            return jsonify({'success': True, 'message': 'Клиент создан', 'data': customer}), 201
        return jsonify({'success': False, 'error': 'Error creating customer'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['PUT'])
@track_metrics
def update_customer(customer_id):
    try:
        data = request.get_json()
        customer = db_manager.get_customer(customer_id)
        if not customer:
            return jsonify({'success': False, 'error': f'Клиент {customer_id} не найден'}), 404
        
        updates = {}
        if 'customer_name' in data:
            updates['name'] = data['customer_name']
        if 'email' in data:
            updates['email'] = data['email']
        if 'phone' in data:
            updates['phone'] = data['phone']
        if 'address' in data:
            updates['address'] = data['address']
        if 'city' in data:
            updates['city'] = data['city']
        if 'postal_code' in data:
            updates['postal_code'] = data['postal_code']
        
        if updates:
            result = db_manager.update_customer(customer_id, **updates)
            if result:
                updated_customer = db_manager.get_customer(customer_id)
                return jsonify({'success': True, 'message': 'Updated', 'data': updated_customer}), 200
        
        return jsonify({'success': False, 'error': 'No fields to update'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/customers/<int:customer_id>', methods=['DELETE'])
@track_metrics
def delete_customer(customer_id):
    try:
        customer = db_manager.get_customer(customer_id)
        if not customer:
            return jsonify({'success': False, 'error': f'Клиент {customer_id} не найден'}), 404
        
        result = db_manager.delete_customer(customer_id)
        if result:
            return jsonify({'success': True, 'message': 'Клиент удален'}), 200
        return jsonify({'success': False, 'error': 'Error deleting customer'}), 500
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============= ORDERS =============

@app.route('/api/orders', methods=['GET'])
@track_metrics
def get_orders():
    try:
        orders = db_manager.get_all_orders()
        return jsonify({'success': True, 'data': orders, 'count': len(orders)}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>', methods=['GET'])
@track_metrics
def get_order(order_id):
    try:
        order = db_manager.get_order(order_id)
        if not order:
            return jsonify({'success': False, 'error': f'Заказ {order_id} не найден'}), 404
        return jsonify({'success': True, 'data': order}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/orders', methods=['POST'])
@track_metrics
def create_order():
    try:
        data = request.get_json()
        if not data or 'customer_id' not in data or 'items' not in data:
            return jsonify({'success': False, 'error': 'Required: customer_id, items'}), 400
        
        customer_id = int(data.get('customer_id'))
        items = data.get('items', [])
        
        if not isinstance(items, list) or len(items) == 0:
            return jsonify({'success': False, 'error': 'items must be non-empty list'}), 400
        
        order_id = db_manager.create_order(customer_id, items)
        
        if order_id:
            orders_created.inc()
            order = db_manager.get_order(order_id)
            return jsonify({'success': True, 'message': f'Заказ #{order_id} создан', 'data': order}), 201
        return jsonify({'success': False, 'error': 'Error creating order'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
@track_metrics
def update_order_status(order_id):
    try:
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'success': False, 'error': 'Required: status'}), 400
        
        order = db_manager.get_order(order_id)
        if not order:
            return jsonify({'success': False, 'error': f'Заказ {order_id} не найден'}), 404
        
        result = db_manager.update_order_status(order_id, data.get('status'))
        
        if result:
            updated_order = db_manager.get_order(order_id)
            return jsonify({'success': True, 'message': 'Status updated', 'data': updated_order}), 200
        return jsonify({'success': False, 'error': 'Error updating status'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/orders/<int:order_id>/cancel', methods=['POST'])
@track_metrics
def cancel_order(order_id):
    try:
        order = db_manager.get_order(order_id)
        if not order:
            return jsonify({'success': False, 'error': f'Заказ {order_id} не найден'}), 404
        
        result = db_manager.cancel_order(order_id)
        
        if result:
            updated_order = db_manager.get_order(order_id)
            return jsonify({'success': True, 'message': f'Заказ #{order_id} отменен', 'data': updated_order}), 200
        return jsonify({'success': False, 'error': 'Error canceling order'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============= REPORTS =============

@app.route('/api/reports/inventory', methods=['GET'])
@track_metrics
def inventory_report():
    try:
        report = db_manager.get_inventory_report()
        return jsonify({'success': True, 'type': 'inventory', 'data': report, 'total_items': len(report)}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/reports/sales', methods=['GET'])
@track_metrics
def sales_report():
    try:
        report = db_manager.get_sales_report()
        return jsonify({'success': True, 'type': 'sales', 'data': report}), 200
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============= ERROR HANDLERS =============

@app.errorhandler(404)
def not_found(error):
    return jsonify({'success': False, 'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'success': False, 'error': 'Internal server error'}), 500

@app.before_request
def before_request():
    if request.method != 'OPTIONS':
        print(f"[{datetime.now()}] {request.method} {request.path}")

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)