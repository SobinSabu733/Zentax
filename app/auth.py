from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from datetime import timedelta, datetime
from app import db
from app.models import User
import re

auth_bp = Blueprint('auth', __name__)

def validate_pan(pan):
    pattern = r'^[A-Z]{5}[0-9]{4}[A-Z]$'
    return bool(re.match(pattern, pan))

def validate_aadhaar(aadhaar):
    return len(aadhaar) == 12 and aadhaar.isdigit()

@auth_bp.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    
    # Validate required fields
    required_fields = ['pan_number', 'email', 'password', 'full_name', 
                      'dob', 'mobile', 'aadhaar_number', 'address_line1', 
                      'city', 'state', 'pincode']
    
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    # Validate PAN format
    if not validate_pan(data['pan_number']):
        return jsonify({'error': 'Invalid PAN number format'}), 400
    
    # Validate Aadhaar format
    if not validate_aadhaar(data['aadhaar_number']):
        return jsonify({'error': 'Invalid Aadhaar number format'}), 400
    
    # Check if user already exists
    if User.query.filter_by(pan_number=data['pan_number']).first():
        return jsonify({'error': 'PAN number already registered'}), 409
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    # Create new user
    try:
        user = User(
            pan_number=data['pan_number'],
            email=data['email'],
            full_name=data['full_name'],
            dob=datetime.strptime(data['dob'], '%Y-%m-%d'),
            mobile=data['mobile'],
            aadhaar_number=data['aadhaar_number'],
            address_line1=data['address_line1'],
            address_line2=data.get('address_line2', ''),  # Optional field
            city=data['city'],
            state=data['state'],
            pincode=data['pincode']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully'}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data.get('pan_number') or not data.get('password'):
        return jsonify({'error': 'PAN number and password are required'}), 400
    
    user = User.query.filter_by(pan_number=data['pan_number']).first()
    
    if user and user.check_password(data['password']):
        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(days=1)
        )
        return jsonify({
            'access_token': access_token,
            'user': {
                'pan_number': user.pan_number,
                'email': user.email,
                'full_name': user.full_name
            }
        }), 200
    
    return jsonify({'error': 'Invalid credentials'}), 401

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': 'User not found'}), 404
    
    return jsonify({
        'pan_number': user.pan_number,
        'email': user.email,
        'full_name': user.full_name,
        'mobile': user.mobile,
        'dob': user.dob.strftime('%Y-%m-%d'),
        'address': {
            'line1': user.address_line1,
            'line2': user.address_line2,
            'city': user.city,
            'state': user.state,
            'pincode': user.pincode
        }
    }), 200