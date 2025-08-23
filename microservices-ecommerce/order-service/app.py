from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
import requests
import jwt
from functools import wraps
from datetime import datetime

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///orders.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['USER_SERVICE_URL'] = os.environ.get('USER_SERVICE_URL', 'http://localhost:5001')
app.config['PRODUCT_SERVICE_URL'] = os.environ.get('PRODUCT_SERVICE_URL', 'http://localhost:5002')

db = SQLAlchemy(app)

# Order Model
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'product_id': self.product_id,
            'quantity': self.quantity,
            'total_price': self.total_price,
            'status': self.status,
            'created_at': self.created_at.isoformat()
        }

# JWT Token decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user_id = data['user_id']
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        
        return f(current_user_id, *args, **kwargs)
    return decorated

# Helper function to get product info
def get_product_info(product_id):
    try:
        response = requests.get(f"{app.config['PRODUCT_SERVICE_URL']}/products/{product_id}")
        if response.status_code == 200:
            return response.json()['product']
        return None
    except:
        return None

# Helper function to update product stock
def update_product_stock(product_id, new_stock):
    try:
        response = requests.put(
            f"{app.config['PRODUCT_SERVICE_URL']}/products/{product_id}/stock",
            json={'stock': new_stock}
        )
        return response.status_code == 200
    except:
        return False

# Routes
@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'service': 'order-service'})

@app.route('/orders', methods=['POST'])
@token_required
def create_order(current_user_id):
    data = request.get_json()
    product_id = data['product_id']
    quantity = data['quantity']
    
    # Get product information
    product = get_product_info(product_id)
    if not product:
        return jsonify({'message': 'Product not found'}), 404
    
    # Check stock availability
    if product['stock'] < quantity:
        return jsonify({'message': 'Insufficient stock'}), 400
    
    # Calculate total price
    total_price = product['price'] * quantity
    
    # Create order
    order = Order(
        user_id=current_user_id,
        product_id=product_id,
        quantity=quantity,
        total_price=total_price,
        status='confirmed'
    )
    
    db.session.add(order)
    db.session.commit()
    
    # Update product stock
    new_stock = product['stock'] - quantity
    if update_product_stock(product_id, new_stock):
        return jsonify({
            'message': 'Order created successfully',
            'order': order.to_dict()
        }), 201
    else:
        # Rollback order if stock update fails
        db.session.delete(order)
        db.session.commit()
        return jsonify({'message': 'Failed to update stock'}), 500

@app.route('/orders', methods=['GET'])
@token_required
def get_orders(current_user_id):
    orders = Order.query.filter_by(user_id=current_user_id).all()
    orders_with_products = []
    
    for order in orders:
        order_dict = order.to_dict()
        product = get_product_info(order.product_id)
        if product:
            order_dict['product'] = product
        orders_with_products.append(order_dict)
    
    return jsonify({'orders': orders_with_products})

@app.route('/orders/<int:order_id>', methods=['GET'])
@token_required
def get_order(current_user_id, order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user_id).first()
    if not order:
        return jsonify({'message': 'Order not found'}), 404
    
    order_dict = order.to_dict()
    product = get_product_info(order.product_id)
    if product:
        order_dict['product'] = product
    
    return jsonify({'order': order_dict})

@app.route('/orders/<int:order_id>/status', methods=['PUT'])
@token_required
def update_order_status(current_user_id, order_id):
    order = Order.query.filter_by(id=order_id, user_id=current_user_id).first()
    if not order:
        return jsonify({'message': 'Order not found'}), 404
    
    data = request.get_json()
    new_status = data.get('status')
    
    if new_status in ['pending', 'confirmed', 'shipped', 'delivered', 'cancelled']:
        order.status = new_status
        db.session.commit()
        return jsonify({'message': 'Order status updated', 'order': order.to_dict()})
    
    return jsonify({'message': 'Invalid status'}), 400

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5003, debug=True)