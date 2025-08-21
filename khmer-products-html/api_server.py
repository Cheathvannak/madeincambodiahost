#!/usr/bin/env python3
"""
Flask API Server for Khmer Products Database
Serves product and manufacturer data from SQLite database
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Database configuration
DATABASE_PATH = 'khmer_products.db'

def get_db_connection():
    """Get database connection with row factory for dict-like access"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def dict_from_row(row):
    """Convert sqlite3.Row to dictionary"""
    return dict(row) if row else None

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'database': DATABASE_PATH
    })

@app.route('/api/info', methods=['GET'])
def api_info():
    """API information and available endpoints"""
    return jsonify({
        'name': 'Khmer Products API',
        'version': '1.0.0',
        'endpoints': {
            'GET /api/health': 'Health check',
            'GET /api/info': 'API information',
            'GET /api/manufacturers': 'Get all manufacturers',
            'GET /api/products': 'Get all products (supports ?category=, ?manufacturer=, ?search=)',
            'GET /api/products/<id>': 'Get specific product by ID',
            'GET /api/categories': 'Get all categories',
            'GET /api/stats': 'Get database statistics',
            'POST /api/products': 'Add new product',
            'POST /api/manufacturers': 'Add new manufacturer',
            'DELETE /api/products/<id>': 'Delete product by ID',
            'DELETE /api/manufacturers/<id>': 'Delete manufacturer by ID (if no products reference it)'
        }
    })

@app.route('/api/manufacturers', methods=['GET'])
def get_manufacturers():
    """Get all manufacturers"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM manufacturers ORDER BY name')
        manufacturers = [dict_from_row(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(manufacturers)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get products with optional filtering"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Base query
        query = '''
            SELECT p.*, m.name as manufacturer_name, m.logo_path as manufacturer_logo
            FROM products p
            LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
        '''
        params = []
        conditions = []
        
        # Add filters
        category = request.args.get('category')
        manufacturer = request.args.get('manufacturer')
        search = request.args.get('search')
        
        if category:
            conditions.append('p.category = ?')
            params.append(category)
            
        if manufacturer:
            conditions.append('m.name = ?')
            params.append(manufacturer)
            
        if search:
            conditions.append('(p.name LIKE ? OR p.description LIKE ?)')
            search_term = f'%{search}%'
            params.extend([search_term, search_term])
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
            
        query += ' ORDER BY p.name'
        
        cursor.execute(query, params)
        products = [dict_from_row(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(products)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get specific product by ID"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.*, m.name as manufacturer_name, m.logo_path as manufacturer_logo
            FROM products p
            LEFT JOIN manufacturers m ON p.manufacturer_id = m.id
            WHERE p.id = ?
        ''', (product_id,))
        product = cursor.fetchone()
        conn.close()
        
        if product:
            return jsonify(dict_from_row(product))
        else:
            return jsonify({'error': 'Product not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/categories', methods=['GET'])
def get_categories():
    """Get all categories from categories table"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM categories ORDER BY name')
        categories = [dict_from_row(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify(categories)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/categories', methods=['POST'])
def add_category():
    """Add a new category"""
    try:
        data = request.get_json()
        
        if not data or 'name' not in data:
            return jsonify({'error': 'Category name is required'}), 400
        
        category_name = data['name'].strip()
        if not category_name:
            return jsonify({'error': 'Category name cannot be empty'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if category already exists
        cursor.execute('SELECT id FROM categories WHERE name = ?', (category_name,))
        if cursor.fetchone():
            conn.close()
            return jsonify({'error': 'Category already exists'}), 409
        
        # Insert new category
        cursor.execute('INSERT INTO categories (name) VALUES (?)', (category_name,))
        category_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'id': category_id,
            'name': category_name,
            'message': f'Category "{category_name}" created successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/categories/<int:category_id>', methods=['DELETE'])
def delete_category(category_id):
    """Delete a category by ID (only if no products use it)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if category exists
        cursor.execute('SELECT name FROM categories WHERE id = ?', (category_id,))
        category = cursor.fetchone()
        if not category:
            conn.close()
            return jsonify({'error': 'Category not found'}), 404
        
        category_name = category[0]
        
        # Check if any products use this category
        cursor.execute('SELECT COUNT(*) FROM products WHERE category = ?', (category_name,))
        product_count = cursor.fetchone()[0]
        
        if product_count > 0:
            conn.close()
            return jsonify({
                'error': f'Cannot delete category "{category_name}" because {product_count} product(s) are using it'
            }), 409
        
        # Delete the category
        cursor.execute('DELETE FROM categories WHERE id = ?', (category_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'message': f'Category "{category_name}" deleted successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get database statistics"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get counts
        cursor.execute('SELECT COUNT(*) FROM products')
        product_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM manufacturers')
        manufacturer_count = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(DISTINCT category) FROM products')
        category_count = cursor.fetchone()[0]
        
        # Get category breakdown
        cursor.execute('SELECT category, COUNT(*) FROM products GROUP BY category ORDER BY COUNT(*) DESC')
        category_stats = [{'category': row[0], 'count': row[1]} for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'total_products': product_count,
            'total_manufacturers': manufacturer_count,
            'total_categories': category_count,
            'category_breakdown': category_stats
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products', methods=['POST'])
def add_product():
    """Add new product"""
    try:
        data = request.get_json()
        required_fields = ['name', 'category', 'manufacturer_id']
        
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
            
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO products (name, category, description, image_path, manufacturer_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            data['name'],
            data['category'],
            data.get('description', ''),
            data.get('image_path', ''),
            data['manufacturer_id']
        ))
        
        product_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({'id': product_id, 'message': 'Product added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/manufacturers', methods=['POST'])
def add_manufacturer():
    """Add new manufacturer"""
    try:
        data = request.get_json()
        
        if 'name' not in data:
            return jsonify({'error': 'Name is required'}), 400
            
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO manufacturers (name, description, logo_path)
            VALUES (?, ?, ?)
        ''', (
            data['name'],
            data.get('description', ''),
            data.get('logo_path', '')
        ))
        
        manufacturer_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({'id': manufacturer_id, 'message': 'Manufacturer added successfully'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    """Delete a product by ID"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if product exists
        cursor.execute('SELECT name FROM products WHERE id = ?', (product_id,))
        product = cursor.fetchone()
        
        if not product:
            conn.close()
            return jsonify({'error': 'Product not found'}), 404
            
        # Delete the product
        cursor.execute('DELETE FROM products WHERE id = ?', (product_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'message': f'Product "{product["name"]}" deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/manufacturers/<int:manufacturer_id>', methods=['DELETE'])
def delete_manufacturer(manufacturer_id):
    """Delete a manufacturer by ID (only if no products reference it)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if manufacturer exists
        cursor.execute('SELECT name FROM manufacturers WHERE id = ?', (manufacturer_id,))
        manufacturer = cursor.fetchone()
        
        if not manufacturer:
            conn.close()
            return jsonify({'error': 'Manufacturer not found'}), 404
            
        # Check if any products reference this manufacturer
        cursor.execute('SELECT COUNT(*) as count FROM products WHERE manufacturer_id = ?', (manufacturer_id,))
        product_count = cursor.fetchone()['count']
        
        if product_count > 0:
            conn.close()
            return jsonify({'error': f'Cannot delete manufacturer. {product_count} products are still associated with this manufacturer.'}), 400
            
        # Delete the manufacturer
        cursor.execute('DELETE FROM manufacturers WHERE id = ?', (manufacturer_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'message': f'Manufacturer "{manufacturer["name"]}" deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n🚀 Starting Khmer Products API Server...")
    print("📊 Database:", DATABASE_PATH)
    print("🌐 Server will be available at: http://127.0.0.1:5000")
    print("\n📋 Available endpoints:")
    print("   GET  /api/health          - Health check")
    print("   GET  /api/info            - API information")
    print("   GET  /api/manufacturers   - Get all manufacturers")
    print("   GET  /api/products        - Get all products")
    print("   GET  /api/products?category=X - Filter by category")
    print("   GET  /api/products?manufacturer=X - Filter by manufacturer")
    print("   GET  /api/products?search=X - Search products")
    print("   GET  /api/products/<id>   - Get specific product")
    print("   GET  /api/categories      - Get all categories")
    print("   GET  /api/stats           - Get database statistics")
    print("   POST /api/products        - Add new product")
    print("   POST /api/manufacturers   - Add new manufacturer")
    print("   DELETE /api/products/<id> - Delete product by ID")
    print("   DELETE /api/manufacturers/<id> - Delete manufacturer by ID")
    print("\n✨ Ready to serve data from the database!\n")
    
    app.run(debug=True, host='127.0.0.1', port=5000)