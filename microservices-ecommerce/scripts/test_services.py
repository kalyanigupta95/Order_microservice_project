import requests
import json

BASE_URLS = {
    'user': 'http://localhost:5001',
    'product': 'http://localhost:5002',
    'order': 'http://localhost:5003'
}

def test_health_checks():
    """Test health endpoints for all services"""
    print("Testing health checks...")
    
    for service, url in BASE_URLS.items():
        try:
            response = requests.get(f"{url}/health")
            if response.status_code == 200:
                print(f"✅ {service}-service: {response.json()}")
            else:
                print(f"❌ {service}-service: Failed")
        except Exception as e:
            print(f"❌ {service}-service: {str(e)}")

def test_user_registration_and_login():
    """Test user registration and login"""
    print("\nTesting user registration and login...")
    
    # Register user
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword"
    }
    
    response = requests.post(f"{BASE_URLS['user']}/register", json=user_data)
    if response.status_code == 201:
        print("✅ User registered successfully")
        
        # Login user
        login_data = {
            "username": "testuser",
            "password": "testpassword"
        }
        
        response = requests.post(f"{BASE_URLS['user']}/login", json=login_data)
        if response.status_code == 200:
            token = response.json()['token']
            print("✅ User logged in successfully")
            return token
        else:
            print("❌ Login failed")
    else:
        print(f"❌ Registration failed: {response.json()}")
    
    return None

def test_products():
    """Test product endpoints"""
    print("\nTesting products...")
    
    response = requests.get(f"{BASE_URLS['product']}/products")
    if response.status_code == 200:
        products = response.json()['products']
        print(f"✅ Retrieved {len(products)} products")
        return products
    else:
        print("❌ Failed to retrieve products")
    
    return []

def test_order_creation(token, products):
    """Test order creation"""
    if not token or not products:
        print("❌ Cannot test orders: missing token or products")
        return
    
    print("\nTesting order creation...")
    
    headers = {'Authorization': f'Bearer {token}'}
    order_data = {
        "product_id": products[0]['id'],
        "quantity": 2
    }
    
    response = requests.post(f"{BASE_URLS['order']}/orders", json=order_data, headers=headers)
    if response.status_code == 201:
        print("✅ Order created successfully")
        print(f"Order details: {response.json()}")
        
        # Get user orders
        response = requests.get(f"{BASE_URLS['order']}/orders", headers=headers)
        if response.status_code == 200:
            orders = response.json()['orders']
            print(f"✅ Retrieved {len(orders)} orders")
    else:
        print(f"❌ Order creation failed: {response.json()}")

if __name__ == "__main__":
    test_health_checks()
    token = test_user_registration_and_login()
    products = test_products()
    test_order_creation(token, products)