from flask import Blueprint, jsonify, request, session
from src.models.user import User, Product, Order, CartItem, WishlistItem, db
import requests
from datetime import datetime

user_bp = Blueprint('user', __name__)

# Authentication routes
@user_bp.route('/auth/register', methods=['POST'])
def register():
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['name', 'email', 'roblox_username', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400
        
        # Check if email already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Create new user
        user = User(
            name=data['name'],
            email=data['email'],
            roblox_username=data['roblox_username'],
            phone=data.get('phone', '')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Set session
        session['user_id'] = user.id
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/auth/login', methods=['POST'])
def login():
    try:
        data = request.json
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if user and user.check_password(data['password']):
            session['user_id'] = user.id
            return jsonify({
                'message': 'Login successful',
                'user': user.to_dict()
            }), 200
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/auth/logout', methods=['POST'])
def logout():
    session.pop('user_id', None)
    return jsonify({'message': 'Logout successful'}), 200

@user_bp.route('/auth/me', methods=['GET'])
def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

# Product routes
@user_bp.route('/products', methods=['GET'])
def get_products():
    try:
        category = request.args.get('category')
        sort_by = request.args.get('sort', 'newest')
        search = request.args.get('search')
        
        query = Product.query.filter_by(is_active=True)
        
        if category and category != 'all':
            query = query.filter_by(category=category)
        
        if search:
            query = query.filter(Product.name.contains(search))
        
        # Apply sorting
        if sort_by == 'price-low':
            query = query.order_by(Product.price.asc())
        elif sort_by == 'price-high':
            query = query.order_by(Product.price.desc())
        elif sort_by == 'popular':
            query = query.order_by(Product.reviews_count.desc())
        else:  # newest
            query = query.order_by(Product.created_at.desc())
        
        products = query.all()
        return jsonify([product.to_dict() for product in products]), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    try:
        product = Product.query.get_or_404(product_id)
        return jsonify(product.to_dict()), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Cart routes
@user_bp.route('/cart', methods=['GET'])
def get_cart():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        cart_items = CartItem.query.filter_by(user_id=user_id).all()
        return jsonify([item.to_dict() for item in cart_items]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/cart', methods=['POST'])
def add_to_cart():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.json
        product_id = data.get('product_id')
        quantity = data.get('quantity', 1)
        
        if not product_id:
            return jsonify({'error': 'Product ID is required'}), 400
        
        # Check if product exists
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        # Check if item already in cart
        existing_item = CartItem.query.filter_by(user_id=user_id, product_id=product_id).first()
        
        if existing_item:
            existing_item.quantity += quantity
        else:
            cart_item = CartItem(user_id=user_id, product_id=product_id, quantity=quantity)
            db.session.add(cart_item)
        
        db.session.commit()
        return jsonify({'message': 'Item added to cart'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/cart/<int:item_id>', methods=['PUT'])
def update_cart_item(item_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.json
        quantity = data.get('quantity')
        
        if quantity is None or quantity < 0:
            return jsonify({'error': 'Valid quantity is required'}), 400
        
        cart_item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        if not cart_item:
            return jsonify({'error': 'Cart item not found'}), 404
        
        if quantity == 0:
            db.session.delete(cart_item)
        else:
            cart_item.quantity = quantity
        
        db.session.commit()
        return jsonify({'message': 'Cart updated'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/cart/<int:item_id>', methods=['DELETE'])
def remove_from_cart(item_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        cart_item = CartItem.query.filter_by(id=item_id, user_id=user_id).first()
        if not cart_item:
            return jsonify({'error': 'Cart item not found'}), 404
        
        db.session.delete(cart_item)
        db.session.commit()
        return jsonify({'message': 'Item removed from cart'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Wishlist routes
@user_bp.route('/wishlist', methods=['GET'])
def get_wishlist():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        wishlist_items = WishlistItem.query.filter_by(user_id=user_id).all()
        return jsonify([item.to_dict() for item in wishlist_items]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/wishlist', methods=['POST'])
def add_to_wishlist():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.json
        product_id = data.get('product_id')
        
        if not product_id:
            return jsonify({'error': 'Product ID is required'}), 400
        
        # Check if product exists
        product = Product.query.get(product_id)
        if not product:
            return jsonify({'error': 'Product not found'}), 404
        
        # Check if already in wishlist
        existing_item = WishlistItem.query.filter_by(user_id=user_id, product_id=product_id).first()
        if existing_item:
            return jsonify({'error': 'Item already in wishlist'}), 400
        
        wishlist_item = WishlistItem(user_id=user_id, product_id=product_id)
        db.session.add(wishlist_item)
        db.session.commit()
        
        return jsonify({'message': 'Item added to wishlist'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/wishlist/<int:product_id>', methods=['DELETE'])
def remove_from_wishlist(product_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        wishlist_item = WishlistItem.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not wishlist_item:
            return jsonify({'error': 'Item not in wishlist'}), 404
        
        db.session.delete(wishlist_item)
        db.session.commit()
        return jsonify({'message': 'Item removed from wishlist'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# Order routes
@user_bp.route('/orders', methods=['GET'])
def get_orders():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        orders = Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
        return jsonify([order.to_dict() for order in orders]), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/orders', methods=['POST'])
def create_order():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        data = request.json
        
        # Validate required fields
        required_fields = ['product_data', 'payment_method', 'total_amount']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'{field} is required'}), 400
        
        # Create order
        order = Order(
            user_id=user_id,
            platform=data.get('platform'),
            map_preference=data.get('map_preference'),
            notes=data.get('notes'),
            payment_method=data['payment_method'],
            total_amount=data['total_amount'],
            status='paid'
        )
        order.set_product_data(data['product_data'])
        
        db.session.add(order)
        db.session.commit()
        
        # Send to Discord webhook
        user = User.query.get(user_id)
        
        # Format product details
        product_details = []
        for item in data['product_data']:
            if isinstance(item, dict) and 'product' in item:
                product_name = item['product'].get('name', 'منتج غير محدد')
                quantity = item.get('quantity', 1)
                price = item['product'].get('price', 0)
                product_details.append(f"• {product_name} (الكمية: {quantity}) - ₹{price}")
            else:
                product_details.append(f"• {str(item)}")
        
        products_text = "\n".join(product_details) if product_details else "لا توجد منتجات"
        
        webhook_data = {
            "content": "🛒 **طلب جديد من متجر لوكا - دفع حقيقي مكتمل!**",
            "embeds": [{
                "title": "✅ تفاصيل الطلب المدفوع",
                "description": f"**رقم الطلب:** #{order.id}\n**حالة الدفع:** مكتمل ✅",
                "color": 0x00ff00,
                "fields": [
                    {"name": "👤 اسم العميل", "value": user.name, "inline": True},
                    {"name": "📧 البريد الإلكتروني", "value": user.email, "inline": True},
                    {"name": "🎮 اسم حساب روبلوكس", "value": user.roblox_username, "inline": True},
                    {"name": "📱 رقم الهاتف", "value": user.phone or "غير محدد", "inline": True},
                    {"name": "🎯 المنصة المطلوبة", "value": data.get('platform', 'غير محدد'), "inline": True},
                    {"name": "🗺️ تفضيل الماب", "value": data.get('map_preference', 'غير محدد'), "inline": True},
                    {"name": "🛍️ تفاصيل المنتجات المطلوبة", "value": products_text, "inline": False},
                    {"name": "💰 المبلغ الإجمالي المدفوع", "value": f"₹{data['total_amount']}", "inline": True},
                    {"name": "💳 طريقة الدفع المستخدمة", "value": data['payment_method'], "inline": True},
                    {"name": "📅 تاريخ ووقت الشراء", "value": datetime.now().strftime('%Y-%m-%d الساعة %H:%M:%S'), "inline": False},
                    {"name": "📝 ملاحظات العميل", "value": data.get('notes', 'لا توجد ملاحظات إضافية'), "inline": False}
                ],
                "timestamp": datetime.now().isoformat(),
                "footer": {
                    "text": "متجر لوكا | نظام الطلبات الآلي",
                    "icon_url": "https://cdn.discordapp.com/emojis/741243929834479616.png"
                },
                "thumbnail": {
                    "url": "https://cdn.discordapp.com/emojis/741243929834479616.png"
                }
            }]
        }
        
        # إرسال رسالة إضافية مع تفاصيل الاتصال
        contact_message = {
            "content": f"📞 **معلومات الاتصال بالعميل:**\n" +
                      f"**الاسم:** {user.name}\n" +
                      f"**الإيميل:** {user.email}\n" +
                      f"**روبلوكس:** {user.roblox_username}\n" +
                      f"**الهاتف:** {user.phone or 'غير محدد'}\n" +
                      f"**المبلغ:** ₹{data['total_amount']}\n" +
                      f"**رقم الطلب:** #{order.id}"
        }
        
        try:
            # إرسال الرسالة الأساسية
            requests.post(
                'https://discord.com/api/webhooks/1402454373786849401/EjjcdU4vhK-y0FOKZP9ottNcDktRXboKYfUtfnuaFV2dDbddNMcqiAPhmhy9S8V9izQG',
                json=webhook_data,
                timeout=10
            )
            
            # إرسال رسالة الاتصال
            requests.post(
                'https://discord.com/api/webhooks/1402454373786849401/EjjcdU4vhK-y0FOKZP9ottNcDktRXboKYfUtfnuaFV2dDbddNMcqiAPhmhy9S8V9izQG',
                json=contact_message,
                timeout=10
            )
        except Exception as webhook_error:
            print(f"Webhook error: {webhook_error}")
            pass  # Don't fail the order if webhook fails
        
        # Clear cart if it was a cart checkout
        if data.get('clear_cart'):
            CartItem.query.filter_by(user_id=user_id).delete()
            db.session.commit()
        
        return jsonify({
            'message': 'Order created successfully',
            'order': order.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# User profile routes
@user_bp.route('/profile', methods=['PUT'])
def update_profile():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.json
        
        # Update allowed fields
        if 'name' in data:
            user.name = data['name']
        if 'phone' in data:
            user.phone = data['phone']
        if 'roblox_username' in data:
            user.roblox_username = data['roblox_username']
        
        db.session.commit()
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@user_bp.route('/change-password', methods=['POST'])
def change_password():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'error': 'Not authenticated'}), 401
    
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.json
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({'error': 'Current and new passwords are required'}), 400
        
        if not user.check_password(current_password):
            return jsonify({'error': 'Current password is incorrect'}), 400
        
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

