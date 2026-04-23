from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)  # Primary key
    pan_number = db.Column(db.String(10), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    mobile = db.Column(db.String(10), nullable=False)
    aadhaar_number = db.Column(db.String(12), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Address fields
    address_line1 = db.Column(db.String(200))
    address_line2 = db.Column(db.String(200))
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(6))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class TaxReturn(db.Model):
    __tablename__ = 'tax_returns'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assessment_year = db.Column(db.String(9), nullable=False)  # Format: 2024-2025
    gross_salary = db.Column(db.Float, default=0.0)
    rental_income = db.Column(db.Float, default=0.0)
    other_income = db.Column(db.Float, default=0.0)
    total_deductions = db.Column(db.Float, default=0.0)
    net_taxable_income = db.Column(db.Float, default=0.0)
    tax_payable = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='draft')  # draft, submitted, processed
    submitted_at = db.Column(db.DateTime)
    
    def calculate_tax(self):
        # Implement Indian tax slab calculation logic here
        # This is a simplified version
        income = self.net_taxable_income
        tax = 0
        
        if income <= 250000:  # Basic exemption limit
            tax = 0
        elif income <= 500000:
            tax = (income - 250000) * 0.05
        elif income <= 1000000:
            tax = 12500 + (income - 500000) * 0.20
        else:
            tax = 112500 + (income - 1000000) * 0.30
            
        # Add cess
        tax = tax + (tax * 0.04)  # 4% cess
        self.tax_payable = tax
        return tax

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    document_type = db.Column(db.String(50), nullable=False)
    assessment_year = db.Column(db.String(9), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, verified, rejected
    uploaded_date = db.Column(db.DateTime, default=datetime.utcnow)
    file_path = db.Column(db.String(255), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'document_type': self.document_type,
            'assessment_year': self.assessment_year,
            'status': self.status,
            'uploaded_date': self.uploaded_date.strftime('%Y-%m-%d %H:%M:%S'),
            'filename': self.filename
        }

def calculate_tax(self):
    try:
        # Implement Indian tax slab calculation logic here
        income = self.net_taxable_income
        tax = 0
        
        if income <= 250000:  # Basic exemption limit
            tax = 0
        elif income <= 500000:
            tax = (income - 250000) * 0.05
        elif income <= 1000000:
            tax = 12500 + (income - 500000) * 0.20
        else:
            tax = 112500 + (income - 1000000) * 0.30
            
        # Add cess
        tax = tax + (tax * 0.04)  # 4% cess
        self.tax_payable = tax
        return tax
    except Exception as e:
        # Log the error
        import logging
        logging.error(f"Error calculating tax: {str(e)}")
        return 0