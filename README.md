# Order_microservice_project
Python Microservice on AWS
# Microservices E-commerce Demo

A simple microservices architecture demo built with Python Flask.

## Services

- **User Service** (Port 5001): User registration and authentication
- **Product Service** (Port 5002): Product catalog management
- **Order Service** (Port 5003): Order processing and management

## Quick Start

1. Install Docker Desktop
2. Clone this repository
3. Run: `cd docker-compose && docker-compose up --build`
4. Test: `cd scripts && python test_services.py`

## API Endpoints

### User Service
- POST /register - Register new user
- POST /login - User login
- GET /users/<id> - Get user details

### Product Service
- GET /products - List all products
- GET /products/<id> - Get product details
- POST /products - Create product (requires auth)

### Order Service
- POST /orders - Create order (requires auth)
- GET /orders - Get user orders (requires auth)
- GET /orders/<id> - Get order details (requires auth)

## Testing

Use the included test script to verify all services are working:
```bash
cd scripts
python test_services.py