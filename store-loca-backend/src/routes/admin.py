from flask import Blueprint, jsonify, request
from src.models.user import Product, db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/products', methods=['POST'])
def create_product():
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['name', 'price', 'category']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        product = Product(
            name=data['name'],
            subtitle=data.get('subtitle'),
            price=data['price'],
            original_price=data.get('original_price'),
            image_url=data.get('image_url'),
            badge=data.get('badge'),
            rating=data.get('rating', 5.0),
            reviews_count=data.get('reviews_count', 0),
            category=data['category'],
            is_new=data.get('is_new', False),
            is_offer=data.get('is_offer', False)
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify({
            'message': 'Product created successfully',
            'product': product.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/products/<int:product_id>', methods=['PUT'])
def update_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        data = request.json
        
        # Update allowed fields
        updatable_fields = [
            'name', 'subtitle', 'price', 'original_price', 'image_url',
            'badge', 'rating', 'reviews_count', 'category', 'is_new', 'is_offer', 'is_active'
        ]
        
        for field in updatable_fields:
            if field in data:
                setattr(product, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Product updated successfully',
            'product': product.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/products/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        db.session.delete(product)
        db.session.commit()
        
        return jsonify({'message': 'Product deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@admin_bp.route('/seed-products', methods=['POST'])
def seed_products():
    """Seed the database with initial products"""
    try:
        # Check if products already exist
        if Product.query.count() > 0:
            return jsonify({'message': 'Products already exist'}), 200
        
        products_data = [
            {
                'name': 'فاكهة التنين دائمة',
                'subtitle': 'Blox Fruits - دائمة',
                'price': 79,
                'original_price': 115,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '21',
                'rating': 5.0,
                'reviews_count': 79,
                'category': 'blox-fruits',
                'is_new': True,
                'is_offer': True
            },
            {
                'name': 'كيتسوني',
                'subtitle': 'Blox Fruits',
                'price': 95,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/8/8e/Kitsune.png',
                'badge': '22',
                'rating': 5.0,
                'reviews_count': 45,
                'category': 'blox-fruits',
                'is_new': True
            },
            {
                'name': 'Corrupted Kitsune',
                'subtitle': 'Grow A Garden',
                'price': 120,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/8/8e/Kitsune.png',
                'badge': '30',
                'rating': 5.0,
                'reviews_count': 32,
                'category': 'grow-garden'
            },
            {
                'name': 'celestial',
                'subtitle': 'Blox Fruits',
                'price': 85,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '40',
                'rating': 5.0,
                'reviews_count': 28,
                'category': 'blox-fruits'
            },
            {
                'name': 'Vampire\'s set',
                'subtitle': 'Murder Mystery 2',
                'price': 65,
                'image_url': 'https://static.wikia.nocookie.net/murder-mystery-2-official/images/4/4f/VampireFang.png',
                'badge': '23',
                'rating': 5.0,
                'reviews_count': 56,
                'category': 'mm2',
                'is_offer': True
            },
            {
                'name': 'الثعلب الصحراوي Fennec Fox',
                'subtitle': 'Grow A Garden',
                'price': 50,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '29',
                'rating': 5.0,
                'reviews_count': 50,
                'category': 'grow-garden'
            },
            {
                'name': 'Mimic Octopus - اخطبوط',
                'subtitle': 'Grow A Garden',
                'price': 130,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '43',
                'rating': 5.0,
                'reviews_count': 30,
                'category': 'grow-garden'
            },
            {
                'name': 'Queen bee',
                'subtitle': 'Grow A Garden',
                'price': 95,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '18',
                'rating': 5.0,
                'reviews_count': 99,
                'category': 'grow-garden'
            },
            {
                'name': 'دجاجه الزومبي',
                'subtitle': 'Grow A Garden',
                'price': 75,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '25',
                'rating': 5.0,
                'reviews_count': 42,
                'category': 'grow-garden'
            },
            {
                'name': 'DragonFly | تنين',
                'subtitle': 'Grow A Garden',
                'price': 110,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '30',
                'rating': 5.0,
                'reviews_count': 99,
                'category': 'grow-garden'
            },
            {
                'name': 'Disco Bee',
                'subtitle': 'Grow A Garden',
                'price': 60,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '37',
                'rating': 5.0,
                'reviews_count': 50,
                'category': 'grow-garden'
            },
            {
                'name': 'قطه - moon cat',
                'subtitle': 'Grow A Garden',
                'price': 45,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '40',
                'rating': 5.0,
                'reviews_count': 17,
                'category': 'grow-garden'
            },
            {
                'name': 'Red Luger',
                'subtitle': 'Murder Mystery 2',
                'price': 180,
                'image_url': 'https://static.wikia.nocookie.net/murder-mystery-2-official/images/4/4f/VampireFang.png',
                'badge': '38',
                'rating': 5.0,
                'reviews_count': 89,
                'category': 'mm2'
            },
            {
                'name': 'bat',
                'subtitle': 'Blox Fruits',
                'price': 35,
                'image_url': 'https://static.wikia.nocookie.net/blox-fruits/images/c/c9/Dragon.png',
                'badge': '33',
                'rating': 5.0,
                'reviews_count': 25,
                'category': 'blox-fruits'
            },
            {
                'name': '1000 روبوكس',
                'subtitle': 'Robux',
                'price': 25,
                'image_url': 'https://via.placeholder.com/200x200/00A2FF/FFFFFF?text=ROBUX',
                'badge': 'HOT',
                'rating': 5.0,
                'reviews_count': 150,
                'category': 'robux'
            },
            {
                'name': 'حساب بلوكس فروت مستوى 2450',
                'subtitle': 'Blox Fruits Account',
                'price': 200,
                'image_url': 'https://via.placeholder.com/200x200/FF6B35/FFFFFF?text=ACCOUNT',
                'badge': 'VIP',
                'rating': 5.0,
                'reviews_count': 45,
                'category': 'accounts'
            },
            {
                'name': 'Game Pass - Fast Boats',
                'subtitle': 'Blox Fruits',
                'price': 40,
                'image_url': 'https://via.placeholder.com/200x200/4ECDC4/FFFFFF?text=GAMEPASS',
                'badge': 'NEW',
                'rating': 5.0,
                'reviews_count': 67,
                'category': 'gamepass'
            }
        ]
        
        for product_data in products_data:
            product = Product(**product_data)
            db.session.add(product)
        
        db.session.commit()
        
        return jsonify({
            'message': f'Successfully seeded {len(products_data)} products'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

